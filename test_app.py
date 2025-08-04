#!/usr/bin/env python3
"""
Test script for Football Predictions Hub
Verifies all functionality is working correctly
"""

import sys
import subprocess
import time
import requests
from pathlib import Path

def test_dependencies():
    """Test if all required dependencies are available"""
    print("🧪 Testing Dependencies...")
    
    required_modules = [
        'streamlit', 'pandas', 'numpy', 'plotly', 'sklearn', 'requests'
    ]
    
    missing_modules = []
    for module in required_modules:
        try:
            __import__(module)
            print(f"✅ {module} - Available")
        except ImportError:
            missing_modules.append(module)
            print(f"❌ {module} - Missing")
    
    if missing_modules:
        print(f"\n⚠️  Missing modules: {', '.join(missing_modules)}")
        print("💡 Run: pip install --break-system-packages -r requirements.txt")
        return False
    
    print("✅ All dependencies available!")
    return True

def test_simple_app():
    """Test the simple terminal app functionality"""
    print("\n🧪 Testing Simple Terminal App...")
    
    try:
        # Import the simple app
        from streamlit_app_simple import SimpleFootballApp
        
        app = SimpleFootballApp()
        
        # Test data generation
        assert len(app.teams) == 20, "Should have 20 teams"
        assert len(app.matches) > 0, "Should have generated matches"
        assert len(app.league_table) == 20, "Should have 20 teams in table"
        
        # Test prediction functionality
        prediction = app.predict_match("Manchester United", "Liverpool")
        assert 'home_win_prob' in prediction, "Should have home win probability"
        assert 'draw_prob' in prediction, "Should have draw probability"
        assert 'away_win_prob' in prediction, "Should have away win probability"
        assert 'predicted_result' in prediction, "Should have predicted result"
        
        # Test team stats
        stats = app.get_team_stats("Manchester United")
        assert 'team' in stats, "Should have team stats"
        
        print("✅ Simple app functionality working correctly!")
        return True
        
    except Exception as e:
        print(f"❌ Simple app test failed: {e}")
        return False

def test_streamlit_app():
    """Test the Streamlit app components"""
    print("\n🧪 Testing Streamlit App Components...")
    
    try:
        # Test imports
        sys.path.append('.')
        import streamlit_app
        
        # Test API class
        api = streamlit_app.FootballAPI()
        matches = api.get_sample_matches()
        table = api.get_league_table()
        
        assert len(matches) > 0, "Should generate sample matches"
        assert len(table) > 0, "Should generate league table"
        
        # Test prediction model
        model = streamlit_app.PredictionModel()
        model.train_model(matches)
        
        if model.is_trained:
            prediction = model.predict_match("Arsenal", "Chelsea")
            assert 'confidence' in prediction, "Should have confidence level"
            print("✅ ML model working correctly!")
        else:
            print("⚠️  ML model training skipped (insufficient data)")
        
        # Test visualization functions
        viz = streamlit_app.create_match_prediction_viz({
            'home_win_prob': 45.5,
            'draw_prob': 25.0,
            'away_win_prob': 29.5
        })
        assert viz is not None, "Should create prediction visualization"
        
        table_viz = streamlit_app.create_league_table_viz(table)
        assert table_viz is not None, "Should create table visualization"
        
        print("✅ Streamlit app components working correctly!")
        return True
        
    except Exception as e:
        print(f"❌ Streamlit app test failed: {e}")
        return False

def test_streamlit_server():
    """Test if Streamlit server is running"""
    print("\n🧪 Testing Streamlit Server...")
    
    try:
        # Check if server is already running
        response = requests.get("http://localhost:8501/healthz", timeout=5)
        if response.status_code == 200:
            print("✅ Streamlit server is running!")
            
            # Test if the main page loads
            try:
                main_response = requests.get("http://localhost:8501", timeout=10)
                if main_response.status_code == 200:
                    print("✅ Main page loads successfully!")
                else:
                    print(f"⚠️  Main page returned status: {main_response.status_code}")
            except Exception as e:
                print(f"⚠️  Could not test main page: {e}")
            
            return True
        else:
            print(f"❌ Server health check failed: {response.status_code}")
            return False
            
    except requests.exceptions.RequestException:
        print("❌ Streamlit server not running or not accessible")
        print("💡 Start with: streamlit run streamlit_app.py")
        return False

def test_files_structure():
    """Test if all required files are present"""
    print("\n🧪 Testing File Structure...")
    
    required_files = [
        'streamlit_app.py',
        'streamlit_app_simple.py',
        'requirements.txt',
        'setup.sh',
        'README.md'
    ]
    
    missing_files = []
    for file in required_files:
        if Path(file).exists():
            print(f"✅ {file} - Present")
        else:
            missing_files.append(file)
            print(f"❌ {file} - Missing")
    
    if missing_files:
        print(f"\n⚠️  Missing files: {', '.join(missing_files)}")
        return False
    
    print("✅ All required files present!")
    return True

def run_comprehensive_test():
    """Run all tests and provide summary"""
    print("🚀 Football Predictions Hub - Comprehensive Test Suite")
    print("=" * 60)
    
    tests = [
        ("File Structure", test_files_structure),
        ("Dependencies", test_dependencies),
        ("Simple App", test_simple_app),
        ("Streamlit Components", test_streamlit_app),
        ("Streamlit Server", test_streamlit_server)
    ]
    
    results = {}
    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"❌ {test_name} test failed with exception: {e}")
            results[test_name] = False
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(results.values())
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name:<20} {status}")
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Your Football Predictions Hub is ready to use!")
        print("\n🚀 Quick Start:")
        print("   Web App: streamlit run streamlit_app.py")
        print("   Terminal: python3 streamlit_app_simple.py")
        print("\n🙏 Built with GPT, Grok, and Cursor AI!")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Check the output above for details.")
        print("\n💡 Try running the setup script: ./setup.sh")
    
    return passed == total

if __name__ == "__main__":
    success = run_comprehensive_test()
    sys.exit(0 if success else 1)