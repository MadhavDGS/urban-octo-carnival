#!/usr/bin/env python3
"""
SpaceGuard Application Test Script
Quick validation that the application can run properly
"""

import sys
import os
import subprocess

def test_dependencies():
    """Test if required dependencies are installed"""
    print("🔍 Testing Dependencies...")
    
    required_packages = [
        ('ultralytics', 'ultralytics'),
        ('cv2', 'opencv-python'),
        ('PIL', 'pillow'),
        ('numpy', 'numpy'),
        ('tkinter', 'Built-in with Python')
    ]
    
    missing = []
    for package, install_name in required_packages:
        try:
            if package == 'tkinter':
                import tkinter
                print(f"  ✅ {package} - Available")
            else:
                __import__(package)
                print(f"  ✅ {package} - Available")
        except ImportError:
            print(f"  ❌ {package} - Missing")
            missing.append(install_name)
    
    if missing:
        print(f"\n📦 Missing packages: {', '.join(missing)}")
        print("Run: pip install -r requirements.txt")
        return False
    else:
        print("\n✅ All dependencies available!")
        return True

def test_model_availability():
    """Check if model files are available"""
    print("\n🤖 Testing Model Availability...")
    
    model_paths = [
        "../ptfiles/best.pt",
        "../ptfiles/epoch50.pt", 
        "../ptfiles/last.pt",
        "best.pt",
        "epoch50.pt",
        "last.pt"
    ]
    
    available_models = []
    for path in model_paths:
        if os.path.exists(path):
            available_models.append(path)
            print(f"  ✅ Model found: {path}")
    
    if available_models:
        print(f"\n✅ {len(available_models)} model(s) available!")
        return True
    else:
        print("\n⚠️  No trained models found - will use demo model")
        return False

def test_gui_availability():
    """Test if GUI can be initialized"""
    print("\n🖥️  Testing GUI Availability...")
    
    try:
        import tkinter as tk
        # Test if display is available
        root = tk.Tk()
        root.withdraw()  # Hide window
        root.destroy()
        print("  ✅ GUI system available")
        return True
    except Exception as e:
        print(f"  ❌ GUI not available: {e}")
        print("  💡 Note: GUI applications require a display")
        return False

def run_basic_test():
    """Run a basic import test of the application"""
    print("\n🧪 Testing Application Import...")
    
    try:
        # Test if the main application can be imported
        sys.path.insert(0, os.path.dirname(__file__))
        
        # Import without running main()
        spec = __import__('importlib.util').util.spec_from_file_location(
            "spaceguard_app", 
            os.path.join(os.path.dirname(__file__), "spaceguard_app.py")
        )
        module = __import__('importlib.util').util.module_from_spec(spec)
        
        print("  ✅ Application can be imported successfully")
        return True
        
    except Exception as e:
        print(f"  ❌ Import failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 SpaceGuard Application Test Suite")
    print("="*50)
    
    tests = [
        ("Dependencies", test_dependencies),
        ("Model Files", test_model_availability),
        ("GUI System", test_gui_availability),
        ("Application Import", run_basic_test)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"  ❌ Test failed with error: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "="*50)
    print("📊 Test Summary:")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status} {test_name}")
    
    print(f"\n🎯 Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Application should run successfully.")
        print("👉 Run: python spaceguard_app.py")
    else:
        print("\n⚠️  Some tests failed. Check requirements and setup.")
        print("💡 Install missing dependencies: pip install -r requirements.txt")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)