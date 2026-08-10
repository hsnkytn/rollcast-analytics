# rollcast_analytics/probability_engine.py
"""
Real-time probability engine for casino game risk assessment.
Uses Monte Carlo simulations for blackjack and roulette outcomes.
"""

import random
import math
from typing import Dict, List, Tuple
from dataclasses import dataclass
import json

@dataclass
class GameStats:
    """Container for game statistics."""
    total_hands: int
    player_wins: int
    dealer_wins: int
    pushes: int
    house_edge: float

class BlackjackSimulator:
    """Monte Carlo Blackjack simulation engine."""
    
    DECK = [2, 3, 4, 5, 6, 7, 8, 9, 10, 10, 10, 10, 11] * 4  # Ace=11
    
    def __init__(self, num_decks: int = 6):
        self.num_decks = num_decks
        self.reset_deck()
        
    def reset_deck(self):
        """Shuffle and reset the deck."""
        self.deck = self.DECK * self.num_decks
        random.shuffle(self.deck)
        
    def draw_card(self) -> int:
        """Draw a single card from the deck."""
        if len(self.deck) < 20:  # Reshuffle when low
            self.reset_deck()
        return self.deck.pop()
    
    def hand_value(self, hand: List[int]) -> int:
        """Calculate hand value with Ace adjustment."""
        value = sum(hand)
        aces = hand.count(11)
        while value > 21 and aces > 0:
            value -= 10
            aces -= 1
        return value
    
    def play_hand(self) -> Tuple[str, int, int]:
        """
        Simulate a single blackjack hand.
        Returns: (result, player_score, dealer_score)
        """
        player_hand = [self.draw_card(), self.draw_card()]
        dealer_hand = [self.draw_card(), self.draw_card()]
        
        # Player's turn
        while self.hand_value(player_hand) < 17:
            player_hand.append(self.draw_card())
            
        player_score = self.hand_value(player_hand)
        if player_score > 21:
            return "dealer", player_score, self.hand_value(dealer_hand)
            
        # Dealer's turn (stands on soft 17)
        while self.hand_value(dealer_hand) < 17:
            dealer_hand.append(self.draw_card())
            
        dealer_score = self.hand_value(dealer_hand)
        
        if dealer_score > 21:
            return "player", player_score, dealer_score
        elif player_score > dealer_score:
            return "player", player_score, dealer_score
        elif dealer_score > player_score:
            return "dealer", player_score, dealer_score
        else:
            return "push", player_score, dealer_score
    
    def run_simulation(self, num_hands: int = 10000) -> GameStats:
        """Run Monte Carlo simulation."""
        stats = GameStats(0, 0, 0, 0, 0.0)
        
        for _ in range(num_hands):
            result, p_score, d_score = self.play_hand()
            stats.total_hands += 1
            
            if result == "player":
                stats.player_wins += 1
            elif result == "dealer":
                stats.dealer_wins += 1
            else:
                stats.pushes += 1
                
        # Calculate house edge
        net_wins = stats.player_wins - stats.dealer_wins
        stats.house_edge = (net_wins / stats.total_hands) * 100
        
        return stats

def main():
    """Main entry point for risk assessment."""
    sim = BlackjackSimulator(num_decks=6)
    
    print("🃏 Blackjack Monte Carlo Simulation")
    print("=" * 40)
    
    results = sim.run_simulation(100000)
    
    print(f"Total Hands: {results.total_hands:,}")
    print(f"Player Wins: {results.player_wins:,} ({results.player_wins/results.total_hands*100:.2f}%)")
    print(f"Dealer Wins: {results.dealer_wins:,} ({results.dealer_wins/results.total_hands*100:.2f}%)")
    print(f"Pushes: {results.pushes:,} ({results.pushes/results.total_hands*100:.2f}%)")
    print(f"House Edge: {results.house_edge:.3f}%")
    
    # Export for API
    with open("simulation_results.json", "w") as f:
        json.dump(results.__dict__, f, indent=2)
    
    return results

if __name__ == "__main__":
    main()