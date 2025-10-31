"""
Poker Game Simulator
Simulates full poker games to test and train the bot
"""

import random
from typing import List, Dict
from poker_bot_engine import *

class Deck:
    """Standard 52-card deck"""
    
    def __init__(self):
        self.cards = []
        self.reset()
    
    def reset(self):
        """Reset deck with all 52 cards"""
        self.cards = []
        for suit in Suit:
            for rank in Rank:
                self.cards.append(Card(rank, suit))
        self.shuffle()
    
    def shuffle(self):
        """Shuffle the deck"""
        random.shuffle(self.cards)
    
    def deal_card(self) -> Card:
        """Deal one card from the deck"""
        if not self.cards:
            raise ValueError("Cannot deal from empty deck")
        return self.cards.pop()
    
    def deal_cards(self, num_cards: int) -> List[Card]:
        """Deal multiple cards"""
        return [self.deal_card() for _ in range(num_cards)]

class PokerGame:
    """Simulates a complete poker game"""
    
    def __init__(self, players: List[str], starting_chips: int = 1000, 
                 small_blind: int = 5, big_blind: int = 10):
        self.player_names = players
        self.starting_chips = starting_chips
        self.small_blind = small_blind
        self.big_blind = big_blind
        self.deck = Deck()
        self.bots = {}
        
        # Create bots for each player
        for name in players:
            self.bots[name] = PokerBot(name, starting_chips)
    
    def play_tournament(self, num_hands: int = 100) -> Dict:
        """Play a tournament of multiple hands"""
        results = {name: [] for name in self.player_names}
        
        for hand_num in range(num_hands):
            if hand_num % 10 == 0:
                print(f"Playing hand {hand_num + 1}/{num_hands}")
            
            # Play one hand
            hand_results = self.play_single_hand()
            
            # Record results
            for name, winnings in hand_results.items():
                results[name].append(winnings)
                self.bots[name].update_result(winnings)
        
        return self._compile_tournament_results(results)
    
    def play_single_hand(self) -> Dict[str, int]:
        """Play a single hand of poker"""
        # Reset deck and shuffle
        self.deck.reset()
        
        # Create players for this hand
        active_players = []
        for i, name in enumerate(self.player_names):
            if self.bots[name].chips >= self.big_blind:  # Can afford to play
                hole_cards = self.deck.deal_cards(2)
                player = Player(name, self.bots[name].chips, hole_cards, i)
                active_players.append(player)
        
        if len(active_players) < 2:
            return {name: 0 for name in self.player_names}
        
        # Create game state
        game_state = GameState(active_players, self.small_blind, self.big_blind)
        
        # Post blinds
        self._post_blinds(game_state)
        
        # Pre-flop betting
        self._betting_round(game_state, 0)
        
        if self._count_active_players(game_state) <= 1:
            return self._distribute_pot(game_state)
        
        # Flop
        self.deck.deal_card()  # Burn card
        game_state.community_cards.extend(self.deck.deal_cards(3))
        game_state.betting_round = 1
        self._betting_round(game_state, 1)
        
        if self._count_active_players(game_state) <= 1:
            return self._distribute_pot(game_state)
        
        # Turn
        self.deck.deal_card()  # Burn card
        game_state.community_cards.append(self.deck.deal_card())
        game_state.betting_round = 2
        self._betting_round(game_state, 2)
        
        if self._count_active_players(game_state) <= 1:
            return self._distribute_pot(game_state)
        
        # River
        self.deck.deal_card()  # Burn card
        game_state.community_cards.append(self.deck.deal_card())
        game_state.betting_round = 3
        self._betting_round(game_state, 3)
        
        # Showdown
        return self._showdown(game_state)
    
    def _post_blinds(self, game_state: GameState):
        """Post small and big blinds"""
        if len(game_state.players) >= 2:
            # Small blind
            sb_player = game_state.players[1 % len(game_state.players)]
            sb_player.current_bet = self.small_blind
            sb_player.chips -= self.small_blind
            game_state.pot += self.small_blind
            
            # Big blind
            bb_player = game_state.players[2 % len(game_state.players)]
            bb_player.current_bet = self.big_blind
            bb_player.chips -= self.big_blind
            game_state.pot += self.big_blind
            game_state.current_bet = self.big_blind
    
    def _betting_round(self, game_state: GameState, round_num: int):
        """Conduct a betting round"""
        players_to_act = [p for p in game_state.players if p.is_active and p.chips > 0]
        
        if len(players_to_act) <= 1:
            return
        
        # Start after big blind in pre-flop, otherwise start with first active player
        start_pos = 3 % len(game_state.players) if round_num == 0 else 0
        
        betting_complete = False
        last_raiser = None
        
        while not betting_complete:
            all_called = True
            
            for i in range(len(game_state.players)):
                player_idx = (start_pos + i) % len(game_state.players)
                player = game_state.players[player_idx]
                
                if not player.is_active or player.chips == 0:
                    continue
                
                # Check if player needs to act
                if player.current_bet < game_state.current_bet:
                    action, amount = self.bots[player.name].play_hand(player, game_state)
                    
                    if action == Action.FOLD:
                        player.is_active = False
                    elif action == Action.CALL:
                        call_amount = min(game_state.current_bet - player.current_bet, player.chips)
                        player.chips -= call_amount
                        player.current_bet += call_amount
                        game_state.pot += call_amount
                    elif action == Action.RAISE:
                        # Ensure minimum raise
                        min_raise = game_state.current_bet - player.current_bet + self.big_blind
                        raise_amount = max(amount, min_raise)
                        raise_amount = min(raise_amount, player.chips + player.current_bet)
                        
                        total_bet = raise_amount
                        additional_bet = total_bet - player.current_bet
                        
                        player.chips -= additional_bet
                        game_state.pot += additional_bet
                        player.current_bet = total_bet
                        game_state.current_bet = total_bet
                        last_raiser = player
                        all_called = False
                    elif action == Action.CHECK:
                        if player.current_bet < game_state.current_bet:
                            # Can't check if there's a bet to call
                            player.is_active = False
            
            # Check if betting is complete
            active_players = [p for p in game_state.players if p.is_active]
            if len(active_players) <= 1:
                betting_complete = True
            elif all_called:
                betting_complete = True
        
        # Reset current bets for next round
        for player in game_state.players:
            player.current_bet = 0
        game_state.current_bet = 0
    
    def _count_active_players(self, game_state: GameState) -> int:
        """Count players still in the hand"""
        return sum(1 for p in game_state.players if p.is_active)
    
    def _distribute_pot(self, game_state: GameState) -> Dict[str, int]:
        """Distribute pot when only one player remains"""
        results = {name: 0 for name in self.player_names}
        
        active_players = [p for p in game_state.players if p.is_active]
        if len(active_players) == 1:
            winner = active_players[0]
            results[winner.name] = game_state.pot
            self.bots[winner.name].chips += game_state.pot
        
        return results
    
    def _showdown(self, game_state: GameState) -> Dict[str, int]:
        """Determine winner at showdown"""
        results = {name: 0 for name in self.player_names}
        
        active_players = [p for p in game_state.players if p.is_active]
        if len(active_players) <= 1:
            return self._distribute_pot(game_state)
        
        # Evaluate all hands
        hand_evaluator = HandEvaluator()
        player_hands = []
        
        for player in active_players:
            all_cards = player.hole_cards + game_state.community_cards
            hand_rank, tiebreakers = hand_evaluator.evaluate_hand(all_cards)
            player_hands.append((player, hand_rank, tiebreakers))
        
        # Sort by hand strength (best first)
        player_hands.sort(key=lambda x: (x[1].value, x[2]), reverse=True)
        
        # Find winners (handle ties)
        best_rank = player_hands[0][1]
        best_tiebreakers = player_hands[0][2]
        
        winners = []
        for player, rank, tiebreakers in player_hands:
            if rank == best_rank and tiebreakers == best_tiebreakers:
                winners.append(player)
            else:
                break
        
        # Split pot among winners
        winnings_per_player = game_state.pot // len(winners)
        remainder = game_state.pot % len(winners)
        
        for i, winner in enumerate(winners):
            winnings = winnings_per_player
            if i < remainder:  # Distribute remainder
                winnings += 1
            results[winner.name] = winnings
            self.bots[winner.name].chips += winnings
        
        return results
    
    def _compile_tournament_results(self, results: Dict[str, List[int]]) -> Dict:
        """Compile final tournament statistics"""
        tournament_stats = {}
        
        for name in self.player_names:
            winnings = results[name]
            total_winnings = sum(winnings)
            games_played = len(winnings)
            
            tournament_stats[name] = {
                'total_winnings': total_winnings,
                'games_played': games_played,
                'avg_winnings': total_winnings / games_played if games_played > 0 else 0,
                'win_rate': sum(1 for w in winnings if w > 0) / games_played if games_played > 0 else 0,
                'final_chips': self.bots[name].chips,
                'roi': ((self.bots[name].chips - self.starting_chips) / self.starting_chips) * 100,
                'bot_stats': self.bots[name].get_stats()
            }
        
        return tournament_stats

def run_simulation():
    """Run a poker simulation with multiple bots"""
    print("🃏 Starting Poker Bot Simulation")
    print("=" * 50)
    
    # Create players
    players = ["AggressiveBot", "ConservativeBot", "BalancedBot", "RandomBot"]
    
    # Create game
    game = PokerGame(players, starting_chips=1000, small_blind=5, big_blind=10)
    
    # Modify one bot to be more aggressive for testing
    game.bots["AggressiveBot"].strategy.opponent_model = OpponentModel()
    
    # Run tournament
    print("Running 100-hand tournament...")
    results = game.play_tournament(100)
    
    # Display results
    print("\n🏆 Tournament Results")
    print("=" * 50)
    
    # Sort by final chips
    sorted_results = sorted(results.items(), key=lambda x: x[1]['final_chips'], reverse=True)
    
    for i, (name, stats) in enumerate(sorted_results, 1):
        print(f"\n{i}. {name}")
        print(f"   Final Chips: {stats['final_chips']:,}")
        print(f"   ROI: {stats['roi']:.1f}%")
        print(f"   Win Rate: {stats['win_rate']:.1%}")
        print(f"   Avg Winnings: {stats['avg_winnings']:.1f}")
        print(f"   Games Played: {stats['games_played']}")
    
    print(f"\n💡 Best Performer: {sorted_results[0][0]} with {sorted_results[0][1]['roi']:.1f}% ROI")

if __name__ == "__main__":
    run_simulation()
