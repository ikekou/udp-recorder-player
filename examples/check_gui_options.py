#!/usr/bin/env python3
"""GUI ライブラリの利用可能性チェック

現在の環境で利用可能なGUIライブラリを調査
"""

import sys
import subprocess
import importlib

def check_import(module_name, description):
    """モジュールのインポート可能性をチェック"""
    try:
        importlib.import_module(module_name)
        print(f"✅ {description} ({module_name}) - 利用可能")
        return True
    except ImportError as e:
        print(f"❌ {description} ({module_name}) - 利用不可: {e}")
        return False

def check_pip_package(package_name, description):
    """pipパッケージのインストール可能性をチェック"""
    try:
        result = subprocess.run([sys.executable, '-m', 'pip', 'show', package_name], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ {description} ({package_name}) - インストール済み")
            return True
        else:
            result = subprocess.run([sys.executable, '-m', 'pip', 'install', '--dry-run', package_name], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                print(f"🔶 {description} ({package_name}) - インストール可能")
                return "installable"
            else:
                print(f"❌ {description} ({package_name}) - インストール不可")
                return False
    except Exception as e:
        print(f"❌ {description} ({package_name}) - チェック失敗: {e}")
        return False

def main():
    print("=== GUI ライブラリ利用可能性チェック ===\n")
    
    print("1. 標準ライブラリ GUI:")
    check_import("tkinter", "Tkinter")
    
    print("\n2. Web ベース GUI:")
    check_import("flask", "Flask")
    check_import("fastapi", "FastAPI")
    check_import("uvicorn", "Uvicorn (FastAPI server)")
    check_import("jinja2", "Jinja2 (テンプレート)")
    
    print("\n3. デスクトップ GUI ライブラリ:")
    check_import("PyQt5", "PyQt5")
    check_import("PyQt6", "PyQt6")
    check_import("PySide2", "PySide2")
    check_import("PySide6", "PySide6")
    check_import("kivy", "Kivy")
    
    print("\n4. 軽量 GUI ライブラリ:")
    check_import("tkinter.ttk", "Tkinter TTK")
    check_import("customtkinter", "CustomTkinter")
    check_import("ttkbootstrap", "TTK Bootstrap")
    
    print("\n5. インストール可能性チェック:")
    packages_to_check = [
        ("flask", "Flask"),
        ("fastapi", "FastAPI"),
        ("uvicorn", "Uvicorn"),
        ("PyQt5", "PyQt5"),
        ("PyQt6", "PyQt6"),
        ("kivy", "Kivy"),
        ("customtkinter", "CustomTkinter"),
        ("gradio", "Gradio"),
        ("streamlit", "Streamlit")
    ]
    
    for package, description in packages_to_check:
        check_pip_package(package, description)
    
    print("\n=== 推奨事項 ===")
    print("1. Web ベース GUI (Flask/FastAPI + HTML/CSS/JS)")
    print("   - ブラウザで動作、テスト容易")
    print("   - クロスプラットフォーム対応")
    print("   - REST API として CLI機能も統合可能")
    
    print("\n2. PyQt5/6 または PySide2/6")
    print("   - ネイティブデスクトップアプリ")
    print("   - 豊富なウィジェット")
    print("   - プロフェッショナルな外観")
    
    print("\n3. Gradio または Streamlit")
    print("   - 簡単なWeb UI作成")
    print("   - データサイエンス向けだが汎用利用可能")
    print("   - 最小限のコードで実装可能")

if __name__ == "__main__":
    main()
