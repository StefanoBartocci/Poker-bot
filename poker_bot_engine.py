"""
Advanced Poker Bot Engine
A comprehensive Texas Hold'em poker bot with proper architecture
"""

import random
from enum import Enum
from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple
import itertools

class Suit(Enum):
    HEARTS = "♥"
    DIAMONDS = "♦"
    CLUBS = "♣"
    SPADES = "♠"

class Rank(Enum):
    TWO = 2
    THREE = 3
    FOUR = 4
    FIVE = 5
    SIX = 6
    SEVEN = 7
    EIGHT = 8
    NINE = 9
    TEN = 10
    JACK = 11
    QUEEN = 12
    KING = 13
    ACE = 14

class HandRank(Enum):
    HIGH_CARD = 1
    PAIR = 2
    TWO_PAIR = 3
    THREE_OF_A_KIND = 4
    STRAIGHT = 5
    FLUSH = 6
    FULL_HOUSE = 7
    FOUR_OF_A_KIND = 8
    STRAIGHT_FLUSH = 9
    ROYAL_FLUSH = 10

class Action(Enum):
    FOLD = "fold"
    CHECK = "check"
    CALL = "call"
    RAISE = "raise"
    ALL_IN = "all_in"

@dataclass
class Card:
    rank: Rank
    suit: Suit
    
    def __str__(self):
        return f"{self.rank.name}{self.suit.value}"
    
    def __repr__(self):
        return self.__str__()

@dataclass
class Player:
    name: str
    chips: int
    hole_cards: List[Card]
    position: int
    is_active: bool = True
    current_bet: int = 0
    
class HandEvaluator:
    """Rule-based hand evaluation - much more reliable than ML"""
    
    @staticmethod
    def evaluate_hand(cards: List[Card]) -> Tuple[HandRank, List[int]]:
        """
        Evaluate a 5-7 card hand and return the best possible hand rank and tiebreakers
        Returns: (HandRank, [tiebreaker values in descending order])
        """
        if len(cards) < 5:
            raise ValueError("Need at least 5 cards to evaluate")
        
        # Get all possible 5-card combinations
        best_hand = None
        best_rank = HandRank.HIGH_CARD
        best_tiebreakers = []
        
        for combo in itertools.combinations(cards, 5):
            rank, tiebreakers = HandEvaluator._evaluate_five_cards(list(combo))
            if rank.value > best_rank.value:
                best_hand = combo
                best_rank = rank
                best_tiebreakers = tiebreakers
        
        return best_rank, best_tiebreakers
    
    @staticmethod
    def _evaluate_five_cards(cards: List[Card]) -> Tuple[HandRank, List[int]]:
        """Evaluate exactly 5 cards"""
        ranks = [card.rank.value for card in cards]
        suits = [card.suit for card in cards]
        
        # Count ranks
        rank_counts = {}
        for rank in ranks:
            rank_counts[rank] = rank_counts.get(rank, 0) + 1
        
        # Sort ranks by count, then by rank value
        sorted_ranks = sorted(rank_counts.items(), key=lambda x: (x[1], x[0]), reverse=True)
        
        # Check for flush
        is_flush = len(set(suits)) == 1
        
        # Check for straight
        sorted_unique_ranks = sorted(set(ranks))
        is_straight = False
        straight_high = 0
        
        if len(sorted_unique_ranks) == 5:
            if sorted_unique_ranks[-1] - sorted_unique_ranks[0] == 4:
                is_straight = True
                straight_high = sorted_unique_ranks[-1]
            # Check for A-2-3-4-5 straight (wheel)
            elif sorted_unique_ranks == [2, 3, 4, 5, 14]:
                is_straight = True
                straight_high = 5  # In wheel, 5 is the high card
        
        # Determine hand rank
        counts = [count for rank, count in sorted_ranks]
        
        if is_straight and is_flush:
            if straight_high == 14 and sorted_unique_ranks == [10, 11, 12, 13, 14]:
                return HandRank.ROYAL_FLUSH, [14]
            return HandRank.STRAIGHT_FLUSH, [straight_high]
        
        if counts[0] == 4:
            return HandRank.FOUR_OF_A_KIND, [sorted_ranks[0][0], sorted_ranks[1][0]]
        
        if counts[0] == 3 and counts[1] == 2:
            return HandRank.FULL_HOUSE, [sorted_ranks[0][0], sorted_ranks[1][0]]
        
        if is_flush:
            return HandRank.FLUSH, sorted(ranks, reverse=True)
        
        if is_straight:
            return HandRank.STRAIGHT, [straight_high]
        
        if counts[0] == 3:
            kickers = [rank for rank, count in sorted_ranks[1:]]
            return HandRank.THREE_OF_A_KIND, [sorted_ranks[0][0]] + sorted(kickers, reverse=True)
        
        if counts[0] == 2 and counts[1] == 2:
            pairs = [sorted_ranks[0][0], sorted_ranks[1][0]]
            kicker = sorted_ranks[2][0]
            return HandRank.TWO_PAIR, sorted(pairs, reverse=True) + [kicker]
        
        if counts[0] == 2:
            kickers = [rank for rank, count in sorted_ranks[1:]]
            return HandRank.PAIR, [sorted_ranks[0][0]] + sorted(kickers, reverse=True)
        
        return HandRank.HIGH_CARD, sorted(ranks, reverse=True)

class GameState:
    """Manages the current state of the poker game"""
    
    def __init__(self, players: List[Player], small_blind: int = 1, big_blind: int = 2):
        self.players = players
        self.small_blind = small_blind
        self.big_blind = big_blind
        self.community_cards: List[Card] = []
        self.pot = 0
        self.current_bet = 0
        self.dealer_position = 0
        self.current_player = 0
        self.betting_round = 0  # 0=preflop, 1=flop, 2=turn, 3=river
        
    def get_pot_odds(self, bet_to_call: int) -> float:
        """Calculate pot odds for a given bet"""
        if bet_to_call == 0:
            return float('inf')
        return self.pot / bet_to_call
    
    def get_active_players(self) -> List[Player]:
        """Get list of players still in the hand"""
        return [p for p in self.players if p.is_active]

class OpponentModel:
    """Track opponent behavior patterns"""
    
    def __init__(self):
        self.player_stats = {}
    
    def update_action(self, player_name: str, action: Action, position: str, betting_round: int):
        """Update opponent statistics"""
        if player_name not in self.player_stats:
            self.player_stats[player_name] = {
                'actions': [],
                'vpip': 0,  # Voluntarily Put money In Pot
                'pfr': 0,   # Pre-Flop Raise
                'aggression': 0,
                'total_hands': 0
            }
        
        stats = self.player_stats[player_name]
        stats['actions'].append({
            'action': action,
            'position': position,
            'round': betting_round
        })
        stats['total_hands'] += 1
    
    def get_player_tendency(self, player_name: str) -> Dict:
        """Get aggregated stats for a player"""
        if player_name not in self.player_stats:
            return {'type': 'unknown', 'aggression': 0.5}
        
        stats = self.player_stats[player_name]
        if stats['total_hands'] < 10:
            return {'type': 'unknown', 'aggression': 0.5}
        
        # Calculate basic stats
        aggressive_actions = sum(1 for a in stats['actions'] 
                               if a['action'] in [Action.RAISE, Action.ALL_IN])
        aggression = aggressive_actions / len(stats['actions'])
        
        # Classify player type
        if aggression > 0.3:
            player_type = 'aggressive'
        elif aggression < 0.1:
            player_type = 'passive'
        else:
            player_type = 'balanced'
        
        return {'type': player_type, 'aggression': aggression}

class PokerStrategy:
    """Core strategy engine for making decisions"""
    
    def __init__(self, opponent_model: OpponentModel):
        self.opponent_model = opponent_model
        self.hand_evaluator = HandEvaluator()
    
    def make_decision(self, player: Player, game_state: GameState) -> Tuple[Action, int]:
        """
        Make a decision based on current game state
        Returns: (Action, bet_amount)
        """
        # Calculate hand strength
        all_cards = player.hole_cards + game_state.community_cards
        
        if len(all_cards) >= 5:
            hand_rank, _ = self.hand_evaluator.evaluate_hand(all_cards)
            hand_strength = hand_rank.value / 10.0
        else:
            # Pre-flop hand evaluation
            hand_strength = self._evaluate_preflop_hand(player.hole_cards)
        
        # Calculate pot odds
        bet_to_call = game_state.current_bet - player.current_bet
        pot_odds = game_state.get_pot_odds(bet_to_call) if bet_to_call > 0 else float('inf')
        
        # Position factor (later position is better)
        position_factor = player.position / len(game_state.get_active_players())
        
        # Opponent analysis
        opponents = [p for p in game_state.get_active_players() if p != player]
        avg_aggression = sum(self.opponent_model.get_player_tendency(p.name)['aggression'] 
                           for p in opponents) / max(len(opponents), 1)
        
        # Decision logic
        decision_score = hand_strength + (position_factor * 0.2) - (avg_aggression * 0.1)
        
        # Adjust for pot odds
        if pot_odds < 2.0 and hand_strength < 0.6:
            decision_score -= 0.3
        
        # Make decision
        if decision_score < 0.3:
            return Action.FOLD, 0
        elif decision_score < 0.5:
            if bet_to_call == 0:
                return Action.CHECK, 0
            elif pot_odds > 3.0:
                return Action.CALL, bet_to_call
            else:
                return Action.FOLD, 0
        elif decision_score < 0.7:
            if bet_to_call == 0:
                return Action.CHECK, 0
            else:
                return Action.CALL, bet_to_call
        else:
            # Strong hand - consider raising
            if bet_to_call == 0:
                raise_amount = max(game_state.big_blind, int(game_state.pot * 0.5))
            else:
                raise_amount = bet_to_call + max(game_state.big_blind, int(game_state.pot * 0.3))
            
            if raise_amount <= player.chips:
                return Action.RAISE, raise_amount
            else:
                return Action.CALL, bet_to_call
    
    def _evaluate_preflop_hand(self, hole_cards: List[Card]) -> float:
        """Evaluate pre-flop hand strength (0.0 to 1.0)"""
        if len(hole_cards) != 2:
            return 0.0
        
        card1, card2 = hole_cards
        rank1, rank2 = card1.rank.value, card2.rank.value
        
        # Pocket pairs
        if rank1 == rank2:
            if rank1 >= 10:  # TT+
                return 0.9
            elif rank1 >= 7:  # 77-99
                return 0.7
            else:  # 22-66
                return 0.5
        
        # Suited cards
        is_suited = card1.suit == card2.suit
        high_rank = max(rank1, rank2)
        low_rank = min(rank1, rank2)
        
        # High cards
        if high_rank == 14:  # Ace
            if low_rank >= 10:  # AK, AQ, AJ, AT
                return 0.8 if is_suited else 0.7
            elif low_rank >= 7:  # A9-A7
                return 0.6 if is_suited else 0.4
            else:  # A6-A2
                return 0.5 if is_suited else 0.3
        
        # King high
        if high_rank == 13:  # King
            if low_rank >= 10:  # KQ, KJ, KT
                return 0.7 if is_suited else 0.6
            elif low_rank >= 8:  # K9-K8
                return 0.5 if is_suited else 0.3
        
        # Connected cards
        if abs(rank1 - rank2) <= 1 and min(rank1, rank2) >= 8:
            return 0.6 if is_suited else 0.4
        
        # Suited connectors
        if is_suited and abs(rank1 - rank2) <= 2 and min(rank1, rank2) >= 6:
            return 0.5
        
        return 0.2  # Weak hand

class PokerBot:
    """Main poker bot class"""
    
    def __init__(self, name: str, chips: int):
        self.name = name
        self.chips = chips
        self.opponent_model = OpponentModel()
        self.strategy = PokerStrategy(self.opponent_model)
        self.games_played = 0
        self.total_winnings = 0
    
    def play_hand(self, player: Player, game_state: GameState) -> Tuple[Action, int]:
        """Play a single hand"""
        action, amount = self.strategy.make_decision(player, game_state)
        
        # Update opponent model with our action
        position = "early" if player.position < 3 else "middle" if player.position < 6 else "late"
        self.opponent_model.update_action(self.name, action, position, game_state.betting_round)
        
        return action, amount
    
    def update_result(self, winnings: int):
        """Update bot statistics after a hand"""
        self.games_played += 1
        self.total_winnings += winnings
        self.chips += winnings
    
    def get_stats(self) -> Dict:
        """Get bot performance statistics"""
        if self.games_played == 0:
            return {"games": 0, "avg_winnings": 0, "roi": 0}
        
        avg_winnings = self.total_winnings / self.games_played
        roi = (self.total_winnings / (self.games_played * 100)) * 100  # Assuming 100 chips buy-in
        
        return {
            "games": self.games_played,
            "total_winnings": self.total_winnings,
            "avg_winnings": avg_winnings,
            "roi": roi,
            "current_chips": self.chips
        }

# Example usage and testing
if __name__ == "__main__":
    # Create a simple test
    bot = PokerBot("TestBot", 1000)
    
    # Create test cards
    hole_cards = [
        Card(Rank.ACE, Suit.SPADES),
        Card(Rank.KING, Suit.SPADES)
    ]
    
    # Create test player
    player = Player("TestBot", 1000, hole_cards, 0)
    
    # Create test game state
    game_state = GameState([player], small_blind=5, big_blind=10)
    game_state.pot = 15
    game_state.current_bet = 10
    
    # Make decision
    action, amount = bot.play_hand(player, game_state)
    print(f"Bot decision: {action.value} for {amount} chips")
    print(f"Hand: {hole_cards}")
    print(f"Bot stats: {bot.get_stats()}")
