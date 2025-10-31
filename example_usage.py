"""
Example Usage of the Poker Bot
Demonstrates how to use the poker bot in different scenarios
"""

from poker_bot_engine import *
from poker_simulator import PokerGame

def example_1_basic_decision():
    """Example 1: Basic bot decision making"""
    print("🎯 Example 1: Basic Bot Decision")
    print("-" * 40)
    
    # Create a bot
    bot = PokerBot("ExampleBot", chips=1000)
    
    # Create hole cards (Ace-King suited - strong hand)
    hole_cards = [
        Card(Rank.ACE, Suit.SPADES),
        Card(Rank.KING, Suit.SPADES)
    ]
    
    # Create player
    player = Player("ExampleBot", 1000, hole_cards, position=5)  # Late position
    
    # Create game state with some action
    other_players = [
        Player("Opponent1", 800, [], 0),
        Player("Opponent2", 1200, [], 1),
    ]
    game_state = GameState([player] + other_players, small_blind=5, big_blind=10)
    game_state.pot = 25  # Some action before us
    game_state.current_bet = 15  # Someone raised
    
    # Make decision
    action, amount = bot.play_hand(player, game_state)
    
    print(f"Hand: {hole_cards}")
    print(f"Position: Late (advantageous)")
    print(f"Pot: ${game_state.pot}")
    print(f"Bet to call: ${game_state.current_bet}")
    print(f"🤖 Bot Decision: {action.value.upper()} ${amount}")
    print()

def example_2_hand_evaluation():
    """Example 2: Hand evaluation system"""
    print("🃏 Example 2: Hand Evaluation")
    print("-" * 40)
    
    evaluator = HandEvaluator()
    
    # Test different hands
    test_hands = [
        # Royal Flush
        [Card(Rank.TEN, Suit.SPADES), Card(Rank.JACK, Suit.SPADES), 
         Card(Rank.QUEEN, Suit.SPADES), Card(Rank.KING, Suit.SPADES), 
         Card(Rank.ACE, Suit.SPADES)],
        
        # Full House
        [Card(Rank.ACE, Suit.HEARTS), Card(Rank.ACE, Suit.SPADES),
         Card(Rank.ACE, Suit.CLUBS), Card(Rank.KING, Suit.HEARTS),
         Card(Rank.KING, Suit.SPADES)],
        
        # Pair
        [Card(Rank.ACE, Suit.HEARTS), Card(Rank.ACE, Suit.SPADES),
         Card(Rank.KING, Suit.CLUBS), Card(Rank.QUEEN, Suit.HEARTS),
         Card(Rank.JACK, Suit.SPADES)]
    ]
    
    hand_names = ["Royal Flush", "Full House (Aces over Kings)", "Pair of Aces"]
    
    for i, (cards, name) in enumerate(zip(test_hands, hand_names)):
        hand_rank, tiebreakers = evaluator.evaluate_hand(cards)
        print(f"{i+1}. {name}")
        print(f"   Cards: {cards}")
        print(f"   Rank: {hand_rank.name}")
        print(f"   Strength: {hand_rank.value}/10")
        print()

def example_3_opponent_modeling():
    """Example 3: Opponent modeling in action"""
    print("🎭 Example 3: Opponent Modeling")
    print("-" * 40)
    
    # Create opponent model
    opponent_model = OpponentModel()
    
    # Simulate tracking an aggressive player
    aggressive_actions = [
        (Action.RAISE, "early", 0),
        (Action.RAISE, "middle", 1),
        (Action.RAISE, "late", 0),
        (Action.CALL, "early", 2),
        (Action.RAISE, "late", 1),
    ]
    
    print("Tracking 'AggressivePlayer' actions:")
    for action, position, round_num in aggressive_actions:
        opponent_model.update_action("AggressivePlayer", action, position, round_num)
        print(f"  - {action.value} from {position} position in round {round_num}")
    
    # Get player analysis
    analysis = opponent_model.get_player_tendency("AggressivePlayer")
    print(f"\n📊 Analysis:")
    print(f"   Player Type: {analysis['type']}")
    print(f"   Aggression Level: {analysis['aggression']:.2f}")
    print(f"   Strategy: {'Tighten up against this player' if analysis['aggression'] > 0.5 else 'Can bluff more often'}")
    print()

def example_4_tournament_simulation():
    """Example 4: Small tournament simulation"""
    print("🏆 Example 4: Mini Tournament")
    print("-" * 40)
    
    # Create a small tournament
    players = ["YourBot", "Opponent1", "Opponent2"]
    game = PokerGame(players, starting_chips=500, small_blind=2, big_blind=5)
    
    print("Starting 20-hand mini tournament...")
    results = game.play_tournament(20)
    
    print("\n📈 Results:")
    sorted_results = sorted(results.items(), key=lambda x: x[1]['final_chips'], reverse=True)
    
    for i, (name, stats) in enumerate(sorted_results, 1):
        print(f"{i}. {name}")
        print(f"   Chips: {stats['final_chips']} (ROI: {stats['roi']:.1f}%)")
        print(f"   Win Rate: {stats['win_rate']:.1%}")
    
    winner = sorted_results[0][0]
    print(f"\n🎉 Winner: {winner}!")
    print()

def example_5_custom_strategy():
    """Example 5: Creating a custom strategy"""
    print("🧠 Example 5: Custom Strategy")
    print("-" * 40)
    
    class UltraAggressiveStrategy(PokerStrategy):
        """Custom strategy that's very aggressive"""
        
        def make_decision(self, player, game_state):
            # Get base decision
            action, amount = super().make_decision(player, game_state)
            
            # Make it more aggressive
            if action == Action.CALL and player.chips > game_state.big_blind * 5:
                # Convert calls to raises when we have chips
                raise_amount = min(game_state.pot, player.chips // 3)
                return Action.RAISE, raise_amount
            elif action == Action.CHECK and len(game_state.community_cards) == 0:
                # Always bet pre-flop instead of checking
                bet_amount = game_state.big_blind * 2
                if bet_amount <= player.chips:
                    return Action.RAISE, bet_amount
            
            return action, amount
    
    # Create bot with custom strategy
    bot = PokerBot("AggressiveBot", 1000)
    bot.strategy = UltraAggressiveStrategy(bot.opponent_model)
    
    # Test the custom strategy
    hole_cards = [Card(Rank.QUEEN, Suit.HEARTS), Card(Rank.JACK, Suit.SPADES)]
    player = Player("AggressiveBot", 1000, hole_cards, 3)
    game_state = GameState([player], small_blind=5, big_blind=10)
    
    action, amount = bot.play_hand(player, game_state)
    
    print("Custom Ultra-Aggressive Strategy Test:")
    print(f"Hand: {hole_cards}")
    print(f"🤖 Custom Bot Decision: {action.value.upper()} ${amount}")
    print("Note: This bot converts many calls to raises!")
    print()

def main():
    """Run all examples"""
    print("🚀 Poker Bot Examples")
    print("=" * 50)
    print()
    
    example_1_basic_decision()
    example_2_hand_evaluation()
    example_3_opponent_modeling()
    example_4_tournament_simulation()
    example_5_custom_strategy()
    
    print("✅ All examples completed!")
    print("\n💡 Next Steps:")
    print("1. Modify the strategies in poker_bot_engine.py")
    print("2. Run larger tournaments with poker_simulator.py")
    print("3. Integrate with a real poker platform API")
    print("4. Add machine learning for advanced opponent modeling")

if __name__ == "__main__":
    main()
