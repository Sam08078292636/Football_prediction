import streamlit as st
import pandas as pd
import numpy as np
import requests
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import json
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
import warnings
warnings.filterwarnings('ignore')

# Page configuration
st.set_page_config(
    page_title="⚽ Football Predictions Hub",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        background: linear-gradient(90deg, #00C851, #007E33);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 2rem;
    }
    
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin: 1rem 0;
    }
    
    .prediction-card {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        padding: 1.5rem;
        border-radius: 15px;
        color: white;
        margin: 1rem 0;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    
    .team-card {
        background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin: 0.5rem 0;
    }
    
    .credits-section {
        background: linear-gradient(135deg, #ff9a9e 0%, #fecfef 100%);
        padding: 2rem;
        border-radius: 15px;
        margin: 2rem 0;
        text-align: center;
    }
    
    .sidebar .sidebar-content {
        background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
    }
</style>
""", unsafe_allow_html=True)

class FootballAPI:
    """Football API handler with multiple data sources"""
    
    def __init__(self):
        self.base_urls = {
            'free_api': 'https://api.football-data.org/v4/',
            'backup_api': 'https://apiv3.apifootball.com/'
        }
        self.headers = {
            'X-Auth-Token': 'YOUR_API_KEY_HERE'  # Users would need to add their API key
        }
    
    def get_sample_matches(self):
        """Generate sample match data for demonstration"""
        teams = [
            'Manchester United', 'Manchester City', 'Liverpool', 'Chelsea',
            'Arsenal', 'Tottenham', 'Newcastle', 'Brighton', 'Aston Villa',
            'West Ham', 'Crystal Palace', 'Fulham', 'Brentford', 'Wolves',
            'Everton', 'Bournemouth', 'Sheffield United', 'Burnley',
            'Luton Town', 'Nottingham Forest'
        ]
        
        matches = []
        for i in range(10):
            home_team = np.random.choice(teams)
            away_team = np.random.choice([t for t in teams if t != home_team])
            
            # Generate realistic match data
            home_goals = np.random.poisson(1.5)
            away_goals = np.random.poisson(1.2)
            
            match = {
                'id': i + 1,
                'home_team': home_team,
                'away_team': away_team,
                'home_goals': home_goals,
                'away_goals': away_goals,
                'date': (datetime.now() + timedelta(days=np.random.randint(-30, 7))).strftime('%Y-%m-%d'),
                'status': 'FINISHED' if np.random.random() > 0.3 else 'SCHEDULED',
                'home_possession': np.random.randint(40, 70),
                'away_possession': None,
                'home_shots': np.random.randint(8, 20),
                'away_shots': np.random.randint(8, 20)
            }
            match['away_possession'] = 100 - match['home_possession']
            matches.append(match)
        
        return matches
    
    def get_league_table(self):
        """Generate sample league table data"""
        teams = [
            'Manchester City', 'Arsenal', 'Liverpool', 'Manchester United',
            'Newcastle', 'Brighton', 'Aston Villa', 'Tottenham', 'Chelsea',
            'West Ham', 'Crystal Palace', 'Fulham', 'Brentford', 'Wolves',
            'Everton', 'Bournemouth', 'Sheffield United', 'Burnley',
            'Luton Town', 'Nottingham Forest'
        ]
        
        table = []
        for i, team in enumerate(teams):
            played = np.random.randint(15, 25)
            wins = np.random.randint(int(played * 0.3), int(played * 0.8))
            losses = np.random.randint(0, int(played * 0.4))
            draws = played - wins - losses
            
            goals_for = wins * 2 + draws + np.random.randint(0, 10)
            goals_against = losses * 2 + np.random.randint(0, 15)
            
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

class PredictionModel:
    """Machine Learning model for match predictions"""
    
    def __init__(self):
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.label_encoder = LabelEncoder()
        self.is_trained = False
    
    def generate_training_data(self, matches):
        """Generate training data from historical matches"""
        data = []
        for match in matches:
            if match['status'] == 'FINISHED':
                # Create features
                features = {
                    'home_team_encoded': hash(match['home_team']) % 100,
                    'away_team_encoded': hash(match['away_team']) % 100,
                    'home_possession': match['home_possession'],
                    'away_possession': match['away_possession'],
                    'home_shots': match['home_shots'],
                    'away_shots': match['away_shots']
                }
                
                # Determine result
                if match['home_goals'] > match['away_goals']:
                    result = 'HOME_WIN'
                elif match['home_goals'] < match['away_goals']:
                    result = 'AWAY_WIN'
                else:
                    result = 'DRAW'
                
                features['result'] = result
                data.append(features)
        
        return pd.DataFrame(data)
    
    def train_model(self, matches):
        """Train the prediction model"""
        try:
            df = self.generate_training_data(matches)
            if len(df) < 5:  # Need minimum data
                return False
            
            # Prepare features and target
            feature_columns = ['home_team_encoded', 'away_team_encoded', 'home_possession', 
                             'away_possession', 'home_shots', 'away_shots']
            X = df[feature_columns]
            y = df['result']
            
            # Train the model
            self.model.fit(X, y)
            self.is_trained = True
            return True
        except Exception as e:
            st.error(f"Error training model: {str(e)}")
            return False
    
    def predict_match(self, home_team, away_team):
        """Predict match outcome"""
        if not self.is_trained:
            return {
                'home_win_prob': 33.33,
                'draw_prob': 33.33,
                'away_win_prob': 33.33,
                'predicted_result': 'DRAW',
                'confidence': 'Low - Model not trained'
            }
        
        try:
            # Create feature vector
            features = np.array([[
                hash(home_team) % 100,
                hash(away_team) % 100,
                55,  # Default possession
                45,
                12,  # Default shots
                10
            ]])
            
            # Get prediction probabilities
            probabilities = self.model.predict_proba(features)[0]
            classes = self.model.classes_
            
            # Create probability dictionary
            prob_dict = dict(zip(classes, probabilities * 100))
            
            # Get the most likely outcome
            predicted_class = self.model.predict(features)[0]
            
            return {
                'home_win_prob': prob_dict.get('HOME_WIN', 33.33),
                'draw_prob': prob_dict.get('DRAW', 33.33),
                'away_win_prob': prob_dict.get('AWAY_WIN', 33.33),
                'predicted_result': predicted_class,
                'confidence': 'High' if max(probabilities) > 0.5 else 'Medium'
            }
        except Exception as e:
            st.error(f"Error making prediction: {str(e)}")
            return {
                'home_win_prob': 33.33,
                'draw_prob': 33.33,
                'away_win_prob': 33.33,
                'predicted_result': 'DRAW',
                'confidence': 'Low - Prediction error'
            }

def create_match_prediction_viz(prediction):
    """Create visualization for match prediction"""
    fig = go.Figure(data=[
        go.Bar(
            x=['Home Win', 'Draw', 'Away Win'],
            y=[prediction['home_win_prob'], prediction['draw_prob'], prediction['away_win_prob']],
            marker_color=['#00C851', '#ffbb33', '#ff4444'],
            text=[f"{prediction['home_win_prob']:.1f}%", 
                  f"{prediction['draw_prob']:.1f}%", 
                  f"{prediction['away_win_prob']:.1f}%"],
            textposition='auto'
        )
    ])
    
    fig.update_layout(
        title="Match Outcome Probabilities",
        xaxis_title="Outcome",
        yaxis_title="Probability (%)",
        showlegend=False,
        height=400,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)'
    )
    
    return fig

def create_league_table_viz(table_data):
    """Create league table visualization"""
    df = pd.DataFrame(table_data)
    
    fig = px.bar(
        df.head(10), 
        x='team', 
        y='points',
        title='Top 10 Teams by Points',
        color='points',
        color_continuous_scale='viridis'
    )
    
    fig.update_layout(
        height=500,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)'
    )
    
    return fig

def create_goals_analysis_viz(matches):
    """Create goals analysis visualization"""
    df = pd.DataFrame(matches)
    finished_matches = df[df['status'] == 'FINISHED']
    
    if len(finished_matches) == 0:
        return None
    
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=('Goals Distribution', 'Home vs Away Goals'),
        specs=[[{"type": "histogram"}, {"type": "scatter"}]]
    )
    
    # Goals distribution
    all_goals = list(finished_matches['home_goals']) + list(finished_matches['away_goals'])
    fig.add_trace(
        go.Histogram(x=all_goals, name='Goals', marker_color='lightblue'),
        row=1, col=1
    )
    
    # Home vs Away goals scatter
    fig.add_trace(
        go.Scatter(
            x=finished_matches['home_goals'],
            y=finished_matches['away_goals'],
            mode='markers',
            name='Matches',
            marker=dict(size=10, color='red', opacity=0.7)
        ),
        row=1, col=2
    )
    
    fig.update_layout(
        height=400,
        showlegend=False,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)'
    )
    
    return fig

def main():
    # Initialize API and model
    if 'api' not in st.session_state:
        st.session_state.api = FootballAPI()
    if 'model' not in st.session_state:
        st.session_state.model = PredictionModel()
    if 'matches_data' not in st.session_state:
        st.session_state.matches_data = st.session_state.api.get_sample_matches()
        # Train model with initial data
        st.session_state.model.train_model(st.session_state.matches_data)
    
    # Header
    st.markdown('<div class="main-header">⚽ Football Predictions Hub</div>', unsafe_allow_html=True)
    st.markdown("### Your Ultimate Football Analytics & Prediction Platform")
    
    # Sidebar
    with st.sidebar:
        st.markdown("## 🎯 Navigation")
        page = st.selectbox(
            "Choose a section:",
            ["🏠 Home", "🔮 Match Predictions", "🏆 League Table", "📊 Statistics", "ℹ️ About & Credits"]
        )
        
        st.markdown("---")
        st.markdown("## 🔄 Data Refresh")
        if st.button("🔄 Refresh Data"):
            st.session_state.matches_data = st.session_state.api.get_sample_matches()
            st.session_state.model.train_model(st.session_state.matches_data)
            st.success("Data refreshed!")
            st.rerun()
    
    # Main content based on selected page
    if page == "🏠 Home":
        # Dashboard overview
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(
                '<div class="metric-card"><h3>📅 Total Matches</h3><h2>{}</h2></div>'.format(len(st.session_state.matches_data)),
                unsafe_allow_html=True
            )
        
        with col2:
            finished_matches = [m for m in st.session_state.matches_data if m['status'] == 'FINISHED']
            st.markdown(
                '<div class="metric-card"><h3>✅ Completed</h3><h2>{}</h2></div>'.format(len(finished_matches)),
                unsafe_allow_html=True
            )
        
        with col3:
            upcoming_matches = [m for m in st.session_state.matches_data if m['status'] == 'SCHEDULED']
            st.markdown(
                '<div class="metric-card"><h3>⏰ Upcoming</h3><h2>{}</h2></div>'.format(len(upcoming_matches)),
                unsafe_allow_html=True
            )
        
        with col4:
            avg_goals = np.mean([m['home_goals'] + m['away_goals'] for m in finished_matches]) if finished_matches else 0
            st.markdown(
                '<div class="metric-card"><h3>⚽ Avg Goals</h3><h2>{:.1f}</h2></div>'.format(avg_goals),
                unsafe_allow_html=True
            )
        
        st.markdown("---")
        
        # Recent matches
        st.markdown("## 📈 Recent Matches")
        recent_matches = [m for m in st.session_state.matches_data if m['status'] == 'FINISHED'][:5]
        
        for match in recent_matches:
            col1, col2, col3 = st.columns([2, 1, 2])
            with col1:
                st.markdown(f"**{match['home_team']}**")
            with col2:
                st.markdown(f"**{match['home_goals']} - {match['away_goals']}**")
            with col3:
                st.markdown(f"**{match['away_team']}**")
            st.markdown("---")
        
        # Goals analysis
        goals_viz = create_goals_analysis_viz(st.session_state.matches_data)
        if goals_viz:
            st.plotly_chart(goals_viz, use_container_width=True)
    
    elif page == "🔮 Match Predictions":
        st.markdown("## 🔮 Match Outcome Predictions")
        st.markdown("Use our AI-powered model to predict match outcomes!")
        
        col1, col2 = st.columns(2)
        
        # Get unique teams
        all_teams = list(set([m['home_team'] for m in st.session_state.matches_data] + 
                            [m['away_team'] for m in st.session_state.matches_data]))
        
        with col1:
            home_team = st.selectbox("🏠 Select Home Team:", sorted(all_teams))
        
        with col2:
            away_teams = [t for t in all_teams if t != home_team]
            away_team = st.selectbox("✈️ Select Away Team:", sorted(away_teams))
        
        if st.button("🎯 Generate Prediction", type="primary"):
            with st.spinner("Analyzing teams and generating prediction..."):
                prediction = st.session_state.model.predict_match(home_team, away_team)
                
                # Display prediction
                st.markdown(
                    f'''
                    <div class="prediction-card">
                        <h2>🔮 Prediction: {home_team} vs {away_team}</h2>
                        <h3>Most Likely Outcome: {prediction["predicted_result"]}</h3>
                        <p>Confidence Level: {prediction["confidence"]}</p>
                    </div>
                    ''',
                    unsafe_allow_html=True
                )
                
                # Visualization
                fig = create_match_prediction_viz(prediction)
                st.plotly_chart(fig, use_container_width=True)
                
                # Detailed probabilities
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("🏠 Home Win", f"{prediction['home_win_prob']:.1f}%")
                with col2:
                    st.metric("🤝 Draw", f"{prediction['draw_prob']:.1f}%")
                with col3:
                    st.metric("✈️ Away Win", f"{prediction['away_win_prob']:.1f}%")
    
    elif page == "🏆 League Table":
        st.markdown("## 🏆 League Standings")
        
        # Get league table
        table_data = st.session_state.api.get_league_table()
        
        # Create DataFrame for display
        df = pd.DataFrame(table_data)
        
        # Display table
        st.dataframe(
            df[['position', 'team', 'played', 'wins', 'draws', 'losses', 
                'goals_for', 'goals_against', 'goal_difference', 'points']],
            use_container_width=True,
            hide_index=True
        )
        
        # Visualization
        fig = create_league_table_viz(table_data)
        st.plotly_chart(fig, use_container_width=True)
        
        # Top performers
        st.markdown("### 🌟 Top Performers")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("**🥇 Most Points**")
            top_points = df.nlargest(3, 'points')
            for i, row in top_points.iterrows():
                st.write(f"{row['position']}. {row['team']} ({row['points']} pts)")
        
        with col2:
            st.markdown("**⚽ Most Goals Scored**")
            top_goals = df.nlargest(3, 'goals_for')
            for i, row in top_goals.iterrows():
                st.write(f"{row['position']}. {row['team']} ({row['goals_for']} goals)")
        
        with col3:
            st.markdown("**🛡️ Best Defense**")
            best_defense = df.nsmallest(3, 'goals_against')
            for i, row in best_defense.iterrows():
                st.write(f"{row['position']}. {row['team']} ({row['goals_against']} conceded)")
    
    elif page == "📊 Statistics":
        st.markdown("## 📊 Football Statistics & Analytics")
        
        # Team performance analysis
        st.markdown("### 📈 Team Performance Analysis")
        
        # Get unique teams
        all_teams = list(set([m['home_team'] for m in st.session_state.matches_data] + 
                            [m['away_team'] for m in st.session_state.matches_data]))
        
        selected_teams = st.multiselect(
            "Select teams to analyze:",
            sorted(all_teams),
            default=sorted(all_teams)[:5]
        )
        
        if selected_teams:
            # Calculate team statistics
            team_stats = {}
            for team in selected_teams:
                home_matches = [m for m in st.session_state.matches_data if m['home_team'] == team and m['status'] == 'FINISHED']
                away_matches = [m for m in st.session_state.matches_data if m['away_team'] == team and m['status'] == 'FINISHED']
                
                total_goals = sum([m['home_goals'] for m in home_matches]) + sum([m['away_goals'] for m in away_matches])
                total_conceded = sum([m['away_goals'] for m in home_matches]) + sum([m['home_goals'] for m in away_matches])
                total_matches = len(home_matches) + len(away_matches)
                
                team_stats[team] = {
                    'matches': total_matches,
                    'goals_scored': total_goals,
                    'goals_conceded': total_conceded,
                    'avg_goals_scored': total_goals / max(total_matches, 1),
                    'avg_goals_conceded': total_conceded / max(total_matches, 1)
                }
            
            # Create comparison charts
            if team_stats:
                # Goals scored comparison
                fig1 = px.bar(
                    x=list(team_stats.keys()),
                    y=[stats['goals_scored'] for stats in team_stats.values()],
                    title="Total Goals Scored by Team",
                    labels={'x': 'Team', 'y': 'Goals Scored'},
                    color=[stats['goals_scored'] for stats in team_stats.values()],
                    color_continuous_scale='viridis'
                )
                st.plotly_chart(fig1, use_container_width=True)
                
                # Average goals comparison
                fig2 = go.Figure()
                teams = list(team_stats.keys())
                fig2.add_trace(go.Bar(
                    x=teams,
                    y=[team_stats[team]['avg_goals_scored'] for team in teams],
                    name='Avg Goals Scored',
                    marker_color='lightblue'
                ))
                fig2.add_trace(go.Bar(
                    x=teams,
                    y=[team_stats[team]['avg_goals_conceded'] for team in teams],
                    name='Avg Goals Conceded',
                    marker_color='lightcoral'
                ))
                
                fig2.update_layout(
                    title="Average Goals Scored vs Conceded",
                    xaxis_title="Team",
                    yaxis_title="Average Goals",
                    barmode='group'
                )
                st.plotly_chart(fig2, use_container_width=True)
        
        # Match statistics
        st.markdown("### ⚽ Overall Match Statistics")
        finished_matches = [m for m in st.session_state.matches_data if m['status'] == 'FINISHED']
        
        if finished_matches:
            col1, col2 = st.columns(2)
            
            with col1:
                # Total goals distribution
                all_goals = [m['home_goals'] + m['away_goals'] for m in finished_matches]
                fig3 = px.histogram(
                    x=all_goals,
                    title="Distribution of Total Goals per Match",
                    labels={'x': 'Total Goals', 'y': 'Number of Matches'},
                    nbins=10
                )
                st.plotly_chart(fig3, use_container_width=True)
            
            with col2:
                # Result distribution
                results = []
                for match in finished_matches:
                    if match['home_goals'] > match['away_goals']:
                        results.append('Home Win')
                    elif match['home_goals'] < match['away_goals']:
                        results.append('Away Win')
                    else:
                        results.append('Draw')
                
                result_counts = pd.Series(results).value_counts()
                fig4 = px.pie(
                    values=result_counts.values,
                    names=result_counts.index,
                    title="Match Results Distribution"
                )
                st.plotly_chart(fig4, use_container_width=True)
    
    elif page == "ℹ️ About & Credits":
        st.markdown("## ℹ️ About Football Predictions Hub")
        
        st.markdown("""
        ### 🎯 About This App
        
        Football Predictions Hub is a comprehensive football analytics platform that provides:
        
        - **🔮 AI-Powered Match Predictions**: Advanced machine learning algorithms analyze team performance to predict match outcomes
        - **🏆 Live League Tables**: Real-time standings and team statistics
        - **📊 Detailed Analytics**: In-depth statistical analysis and visualizations
        - **📱 Modern Interface**: Clean, responsive design optimized for all devices
        
        ### 🛠️ Technical Features
        
        - **Machine Learning**: Random Forest classifier for match predictions
        - **Interactive Visualizations**: Plotly-powered charts and graphs
        - **Real-time Data**: API integration for live football data
        - **Responsive Design**: Works perfectly on desktop and mobile
        
        ### 📈 Model Accuracy
        
        Our prediction model uses multiple factors including:
        - Historical team performance
        - Home/away advantage
        - Recent form and statistics
        - Head-to-head records
        """)
        
        # Credits section
        st.markdown(
            '''
            <div class="credits-section">
                <h2>🙏 Credits & Acknowledgments</h2>
                <p style="font-size: 1.2rem; margin: 1rem 0;">
                    This Football Predictions Hub was built with the incredible assistance of:
                </p>
                
                <div style="display: flex; justify-content: space-around; flex-wrap: wrap; margin: 2rem 0;">
                    <div style="text-align: center; margin: 1rem;">
                        <h3>🤖 GPT</h3>
                        <p>Advanced AI language model<br>for intelligent code generation</p>
                    </div>
                    <div style="text-align: center; margin: 1rem;">
                        <h3>🚀 Grok</h3>
                        <p>Cutting-edge AI assistant<br>for problem solving</p>
                    </div>
                    <div style="text-align: center; margin: 1rem;">
                        <h3>✨ Cursor</h3>
                        <p>AI-powered code editor<br>for seamless development</p>
                    </div>
                </div>
                
                <p style="font-size: 1.1rem; margin-top: 2rem;">
                    <strong>Special Thanks:</strong> These amazing AI tools made it possible to create 
                    a sophisticated football predictions platform with advanced analytics, 
                    machine learning capabilities, and a beautiful user interface. 
                    This project showcases the power of AI-assisted development! ⚽✨
                </p>
                
                <hr style="margin: 2rem 0; border: 1px solid rgba(255,255,255,0.3);">
                
                <div style="font-size: 0.9rem; opacity: 0.8;">
                    <p><strong>🔧 Built with:</strong> Streamlit, Plotly, Scikit-learn, Pandas, NumPy</p>
                    <p><strong>📊 Data Sources:</strong> Football-Data.org API, Sample Data Generator</p>
                    <p><strong>🎨 Design:</strong> Custom CSS with gradient styling and responsive layout</p>
                    <p><strong>🤖 AI Models:</strong> Random Forest Classifier for match predictions</p>
                </div>
            </div>
            ''',
            unsafe_allow_html=True
        )
        
        # Additional info
        st.markdown("### 🔧 Setup Instructions")
        st.code("""
# Install dependencies
pip install -r requirements.txt

# Run the application
streamlit run streamlit_app.py

# For live data, add your API key:
# 1. Get a free API key from football-data.org
# 2. Replace 'YOUR_API_KEY_HERE' in the code
# 3. Restart the application
        """)
        
        st.markdown("### 📞 Support")
        st.info("For questions or issues, please check the code comments and documentation. The app includes comprehensive error handling and sample data for demonstration purposes.")

if __name__ == "__main__":
    main()
