# Advanced Poker Bot 🃏

A comprehensive Texas Hold'em poker bot built with proper software architecture and strategic decision-making.

## 🎯 Why This Approach is Better Than the GitHub Project

The referenced GitHub project has several issues:
- **Overcomplicated**: Uses ML for simple rule-based tasks (hand evaluation)
- **Data Dependent**: Requires large datasets that may not be available
- **No Real-time Capability**: More of an analysis tool than a live bot
- **Missing Strategy**: Lacks opponent modeling and position analysis

Our approach:
- ✅ **Rule-based hand evaluation** (100% accurate, no training needed)
- ✅ **Strategic decision making** with position, pot odds, and opponent modeling
- ✅ **Real-time capable** architecture
- ✅ **Comprehensive testing** with full game simulation
- ✅ **Modular design** for easy customization and improvement

## 🏗️ Architecture

### Core Components

1. **Hand Evaluator** (`HandEvaluator`)
   - Rule-based poker hand ranking (Royal Flush to High Card)
   - Handles 5-7 card evaluation with proper tiebreakers
   - 100% accurate, no machine learning required

2. **Game State Manager** (`GameState`)
   - Tracks pot, bets, community cards, player positions
   - Calculates pot odds and game statistics
   - Manages betting rounds and game flow

3. **Strategy Engine** (`PokerStrategy`)
   - Makes decisions based on hand strength, position, pot odds
   - Incorporates opponent modeling and game theory
   - Adjustable aggression and risk tolerance

4. **Opponent Modeling** (`OpponentModel`)
   - Tracks opponent betting patterns and tendencies
   - Classifies players as aggressive, passive, or balanced
   - Adapts strategy based on opponent types

5. **Bot Controller** (`PokerBot`)
   - Main interface for the poker bot
   - Integrates all components for decision making
   - Tracks performance statistics

## 🚀 Quick Start

### Basic Usage

```python
from poker_bot_engine import PokerBot, Player, GameState, Card, Rank, Suit

# Create a bot
bot = PokerBot("MyBot", chips=1000)

# Create a player with hole cards
hole_cards = [Card(Rank.ACE, Suit.SPADES), Card(Rank.KING, Suit.SPADES)]
player = Player("MyBot", 1000, hole_cards, position=0)

# Create game state
game_state = GameState([player], small_blind=5, big_blind=10)

# Make a decision
action, amount = bot.play_hand(player, game_state)
print(f"Decision: {action.value} for {amount} chips")
```

### Run Full Simulation

```bash
python poker_simulator.py
```

This runs a 100-hand tournament between different bot strategies and shows performance statistics.

## 📊 Features

### Hand Evaluation
- **Accurate**: Rule-based evaluation, no ML training required
- **Fast**: Evaluates hands in microseconds
- **Complete**: Handles all poker hand rankings and tiebreakers

### Strategic Decision Making
- **Position Awareness**: Plays tighter in early position, looser in late position
- **Pot Odds Calculation**: Makes mathematically sound decisions
- **Opponent Modeling**: Adapts to different player types
- **Bankroll Management**: Considers stack sizes and tournament dynamics

### Performance Tracking
- **Win Rate**: Percentage of hands won
- **ROI**: Return on investment
- **Average Winnings**: Per-hand performance
- **Opponent Statistics**: Tracks and exploits opponent weaknesses

## 🎮 Game Simulation

The `poker_simulator.py` provides a complete poker game environment:

- **Multi-player tournaments**
- **Realistic betting rounds** (pre-flop, flop, turn, river)
- **Proper pot distribution** and side pot handling
- **Statistical analysis** of bot performance

### Example Output
```
🏆 Tournament Results
==================================================

1. BalancedBot
   Final Chips: 1,247
   ROI: 24.7%
   Win Rate: 23.0%
   Avg Winnings: 2.47
   Games Played: 100

2. AggressiveBot
   Final Chips: 1,156
   ROI: 15.6%
   Win Rate: 19.0%
   Avg Winnings: 1.56
   Games Played: 100
```

## 🔧 Customization

### Adjust Strategy
```python
# Create custom strategy
class CustomStrategy(PokerStrategy):
    def make_decision(self, player, game_state):
        # Your custom logic here
        return super().make_decision(player, game_state)

# Use custom strategy
bot = PokerBot("CustomBot", 1000)
bot.strategy = CustomStrategy(bot.opponent_model)
```

### Modify Aggression
```python
# More aggressive pre-flop play
def custom_preflop_evaluation(self, hole_cards):
    base_strength = self._evaluate_preflop_hand(hole_cards)
    return min(1.0, base_strength * 1.2)  # 20% more aggressive
```

## 🧪 Testing

### Unit Tests
```python
# Test hand evaluation
evaluator = HandEvaluator()
cards = [Card(Rank.ACE, Suit.SPADES), Card(Rank.KING, Suit.SPADES), ...]
hand_rank, tiebreakers = evaluator.evaluate_hand(cards)
assert hand_rank == HandRank.ROYAL_FLUSH
```

### Integration Tests
```python
# Test full game simulation
game = PokerGame(["Bot1", "Bot2"], starting_chips=1000)
results = game.play_tournament(10)
assert sum(results[name]['final_chips'] for name in results) == 2000
```

## 📈 Performance Optimization

### For Live Play
1. **Reduce computation time** by caching hand evaluations
2. **Optimize opponent modeling** with sliding windows
3. **Implement time limits** for decision making

### For Training
1. **Run large simulations** (10,000+ hands) for statistical significance
2. **A/B test strategies** against each other
3. **Analyze specific scenarios** (short stack, bubble play, etc.)

## 🔮 Future Enhancements

### Advanced Features
- **Neural network integration** for opponent modeling
- **Monte Carlo simulation** for complex scenarios
- **Tournament-specific strategies** (ICM, bubble play)
- **Multi-table tournament support**

### Integration Options
- **PokerStars API** integration
- **Discord bot** for casual games
- **Web interface** for human vs bot play
- **Database logging** for long-term analysis

## 📚 Learning Resources

### Poker Theory
- **Pot Odds**: Understanding when to call based on pot size
- **Position Play**: How seating position affects strategy
- **Opponent Types**: Identifying and exploiting different player styles
- **Bankroll Management**: Protecting your chips for long-term success

### Programming Concepts
- **Game Theory**: Mathematical decision making
- **State Machines**: Managing complex game states
- **Statistical Analysis**: Measuring and improving performance
- **Object-Oriented Design**: Clean, maintainable code architecture

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## 📄 License

MIT License - feel free to use this code for learning, personal projects, or commercial applications.

---

**Note**: This bot is for educational purposes. Always follow the terms of service of any poker platform you use it with.
