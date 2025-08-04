#!/usr/bin/env python3
"""
⚽ Football Predictions Hub - Simplified Version
A comprehensive football predictions app that works with minimal dependencies.
"""

import json
import random
import datetime
from typing import Dict, List, Any

class SimpleFootballApp:
    """Simplified Football Predictions App using basic Python"""
    
    def __init__(self):
        self.teams = [
            'Manchester United', 'Manchester City', 'Liverpool', 'Chelsea',
            'Arsenal', 'Tottenham', 'Newcastle', 'Brighton', 'Aston Villa',
            'West Ham', 'Crystal Palace', 'Fulham', 'Brentford', 'Wolves',
            'Everton', 'Bournemouth', 'Sheffield United', 'Burnley',
            'Luton Town', 'Nottingham Forest'
        ]
        self.matches = self.generate_sample_matches()
        self.league_table = self.generate_league_table()
    
    def generate_sample_matches(self) -> List[Dict[str, Any]]:
        """Generate sample match data for demonstration"""
        matches = []
        for i in range(10):
            home_team = random.choice(self.teams)
            away_team = random.choice([t for t in self.teams if t != home_team])
            
            # Generate realistic match data
            home_goals = max(0, int(random.gauss(1.5, 1.2)))
            away_goals = max(0, int(random.gauss(1.2, 1.0)))
            
            match = {
                'id': i + 1,
                'home_team': home_team,
                'away_team': away_team,
                'home_goals': home_goals,
                'away_goals': away_goals,
                'date': (datetime.datetime.now() + datetime.timedelta(days=random.randint(-30, 7))).strftime('%Y-%m-%d'),
                'status': 'FINISHED' if random.random() > 0.3 else 'SCHEDULED',
                'home_possession': random.randint(40, 70),
                'home_shots': random.randint(8, 20),
                'away_shots': random.randint(8, 20)
            }
            match['away_possession'] = 100 - match['home_possession']
            matches.append(match)
        
        return matches
    
    def generate_league_table(self) -> List[Dict[str, Any]]:
        """Generate sample league table data"""
        table = []
        for i, team in enumerate(self.teams):
            played = random.randint(15, 25)
            wins = random.randint(int(played * 0.3), int(played * 0.8))
            losses = random.randint(0, int(played * 0.4))
            draws = played - wins - losses
            
            goals_for = wins * 2 + draws + random.randint(0, 10)
            goals_against = losses * 2 + random.randint(0, 15)
            
            table.append({
                'position': i + 1,
                'team': team,
                'played': played,
                'wins': wins,
                'draws': draws,
                'losses': losses,
                'goals_for': goals_for,
                'goals_against': goals_against,
                'goal_difference': goals_for - goals_against,
                'points': wins * 3 + draws
            })
        
        # Sort by points
        table.sort(key=lambda x: x['points'], reverse=True)
        for i, team in enumerate(table):
            team['position'] = i + 1
        
        return table
    
    def predict_match(self, home_team: str, away_team: str) -> Dict[str, Any]:
        """Simple prediction algorithm"""
        # Get team stats from league table
        home_stats = next((t for t in self.league_table if t['team'] == home_team), None)
        away_stats = next((t for t in self.league_table if t['team'] == away_team), None)
        
        if not home_stats or not away_stats:
            return {
                'home_win_prob': 33.33,
                'draw_prob': 33.33,
                'away_win_prob': 33.33,
                'predicted_result': 'DRAW',
                'confidence': 'Low'
            }
        
        # Simple calculation based on points and goal difference
        home_strength = home_stats['points'] + home_stats['goal_difference'] + 10  # Home advantage
        away_strength = away_stats['points'] + away_stats['goal_difference']
        
        total_strength = home_strength + away_strength + 30  # Base probability
        
        home_win_prob = max(20, min(70, (home_strength / total_strength) * 100))
        away_win_prob = max(20, min(70, (away_strength / total_strength) * 100))
        draw_prob = max(10, 100 - home_win_prob - away_win_prob)
        
        # Normalize probabilities
        total_prob = home_win_prob + draw_prob + away_win_prob
        home_win_prob = (home_win_prob / total_prob) * 100
        draw_prob = (draw_prob / total_prob) * 100
        away_win_prob = (away_win_prob / total_prob) * 100
        
        if home_win_prob > away_win_prob and home_win_prob > draw_prob:
            predicted_result = 'HOME_WIN'
        elif away_win_prob > draw_prob:
            predicted_result = 'AWAY_WIN'
        else:
            predicted_result = 'DRAW'
        
        confidence = 'High' if max(home_win_prob, draw_prob, away_win_prob) > 50 else 'Medium'
        
        return {
            'home_win_prob': round(home_win_prob, 2),
            'draw_prob': round(draw_prob, 2),
            'away_win_prob': round(away_win_prob, 2),
            'predicted_result': predicted_result,
            'confidence': confidence
        }
    
    def get_team_stats(self, team: str) -> Dict[str, Any]:
        """Get detailed statistics for a team"""
        team_data = next((t for t in self.league_table if t['team'] == team), None)
        if not team_data:
            return {}
        
        home_matches = [m for m in self.matches if m['home_team'] == team and m['status'] == 'FINISHED']
        away_matches = [m for m in self.matches if m['away_team'] == team and m['status'] == 'FINISHED']
        
        total_goals_home = sum([m['home_goals'] for m in home_matches])
        total_goals_away = sum([m['away_goals'] for m in away_matches])
        total_conceded_home = sum([m['away_goals'] for m in home_matches])
        total_conceded_away = sum([m['home_goals'] for m in away_matches])
        
        return {
            'team': team,
            'position': team_data['position'],
            'points': team_data['points'],
            'played': team_data['played'],
            'wins': team_data['wins'],
            'draws': team_data['draws'],
            'losses': team_data['losses'],
            'goals_for': team_data['goals_for'],
            'goals_against': team_data['goals_against'],
            'goal_difference': team_data['goal_difference'],
            'home_goals': total_goals_home,
            'away_goals': total_goals_away,
            'home_conceded': total_conceded_home,
            'away_conceded': total_conceded_away,
            'total_matches': len(home_matches) + len(away_matches)
        }
    
    def display_league_table(self):
        """Display the league table in a formatted way"""
        print("\n" + "="*80)
        print("🏆 PREMIER LEAGUE TABLE")
        print("="*80)
        print(f"{'Pos':<4} {'Team':<20} {'P':<3} {'W':<3} {'D':<3} {'L':<3} {'GF':<4} {'GA':<4} {'GD':<5} {'Pts':<4}")
        print("-"*80)
        
        for team in self.league_table[:10]:  # Top 10
            print(f"{team['position']:<4} {team['team']:<20} {team['played']:<3} "
                  f"{team['wins']:<3} {team['draws']:<3} {team['losses']:<3} "
                  f"{team['goals_for']:<4} {team['goals_against']:<4} "
                  f"{team['goal_difference']:+5} {team['points']:<4}")
    
    def display_recent_matches(self):
        """Display recent matches"""
        print("\n" + "="*60)
        print("📈 RECENT MATCHES")
        print("="*60)
        
        finished_matches = [m for m in self.matches if m['status'] == 'FINISHED'][:5]
        for match in finished_matches:
            print(f"{match['home_team']:<18} {match['home_goals']}-{match['away_goals']} {match['away_team']:<18} ({match['date']})")
    
    def interactive_prediction(self):
        """Interactive match prediction"""
        print("\n" + "="*60)
        print("🔮 MATCH PREDICTION")
        print("="*60)
        
        print("\nAvailable teams:")
        for i, team in enumerate(sorted(self.teams), 1):
            print(f"{i:2d}. {team}")
        
        try:
            home_idx = int(input("\nSelect home team (number): ")) - 1
            home_team = sorted(self.teams)[home_idx]
            
            away_teams = [t for t in sorted(self.teams) if t != home_team]
            print(f"\nAvailable away teams (vs {home_team}):")
            for i, team in enumerate(away_teams, 1):
                print(f"{i:2d}. {team}")
            
            away_idx = int(input("\nSelect away team (number): ")) - 1
            away_team = away_teams[away_idx]
            
            prediction = self.predict_match(home_team, away_team)
            
            print(f"\n🎯 PREDICTION: {home_team} vs {away_team}")
            print("-" * 50)
            print(f"🏠 Home Win:  {prediction['home_win_prob']:6.2f}%")
            print(f"🤝 Draw:      {prediction['draw_prob']:6.2f}%")
            print(f"✈️  Away Win:  {prediction['away_win_prob']:6.2f}%")
            print(f"\n🔮 Most Likely: {prediction['predicted_result']}")
            print(f"📊 Confidence:  {prediction['confidence']}")
            
        except (ValueError, IndexError):
            print("❌ Invalid selection. Please try again.")
    
    def show_team_analysis(self):
        """Show detailed team analysis"""
        print("\n" + "="*60)
        print("📊 TEAM ANALYSIS")
        print("="*60)
        
        print("\nAvailable teams:")
        for i, team in enumerate(sorted(self.teams), 1):
            print(f"{i:2d}. {team}")
        
        try:
            team_idx = int(input("\nSelect team for analysis (number): ")) - 1
            team = sorted(self.teams)[team_idx]
            
            stats = self.get_team_stats(team)
            if stats:
                print(f"\n📈 ANALYSIS: {team}")
                print("-" * 40)
                print(f"League Position: {stats['position']}")
                print(f"Points: {stats['points']}")
                print(f"Matches Played: {stats['played']}")
                print(f"Wins/Draws/Losses: {stats['wins']}/{stats['draws']}/{stats['losses']}")
                print(f"Goals For/Against: {stats['goals_for']}/{stats['goals_against']}")
                print(f"Goal Difference: {stats['goal_difference']:+d}")
                if stats['total_matches'] > 0:
                    print(f"Average Goals/Game: {stats['goals_for']/stats['played']:.2f}")
            
        except (ValueError, IndexError):
            print("❌ Invalid selection. Please try again.")
    
    def main_menu(self):
        """Main application menu"""
        print("\n" + "⚽" * 20)
        print("🏆 FOOTBALL PREDICTIONS HUB 🏆")
        print("⚽" * 20)
        print("\n🙏 Credits: Built with assistance from GPT, Grok, and Cursor AI!")
        
        while True:
            print("\n" + "="*40)
            print("📋 MAIN MENU")
            print("="*40)
            print("1. 🏆 View League Table")
            print("2. 📈 Recent Matches")
            print("3. 🔮 Match Prediction")
            print("4. 📊 Team Analysis")
            print("5. 🔄 Refresh Data")
            print("6. ❌ Exit")
            
            try:
                choice = input("\nSelect option (1-6): ").strip()
                
                if choice == '1':
                    self.display_league_table()
                elif choice == '2':
                    self.display_recent_matches()
                elif choice == '3':
                    self.interactive_prediction()
                elif choice == '4':
                    self.show_team_analysis()
                elif choice == '5':
                    print("🔄 Refreshing data...")
                    self.matches = self.generate_sample_matches()
                    self.league_table = self.generate_league_table()
                    print("✅ Data refreshed!")
                elif choice == '6':
                    print("\n👋 Thank you for using Football Predictions Hub!")
                    print("🙏 Special thanks to GPT, Grok, and Cursor for making this possible!")
                    break
                else:
                    print("❌ Invalid option. Please select 1-6.")
                    
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {e}")


def main():
    """Main function to run the football predictions app"""
    print("🚀 Initializing Football Predictions Hub...")
    app = SimpleFootballApp()
    app.main_menu()


if __name__ == "__main__":
    main()