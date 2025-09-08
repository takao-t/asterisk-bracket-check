#!/usr/bin/env python3
# -*- coding: utf-8 -*-

#
# カッコチェッカー Asterisk用
#  ファイル内の括弧の「開き」と「閉じ」をチェックします。
#  チェックできるのは () [] {} "" ''で <> はチェックできません。
#  <>はSIP HEADDER情報等で使うこともありますが、書く場合には慎重に。
#  <>がチェックできないのはAsteriskで比較演算子として使われるケースが
#  あるためです。
#

import sys

def check_bracket(filename):
    """
    ファイル内の括弧とクォーテーションの対応をチェックする関数
    - 括弧の対応: (), [], {} (クォートの内外を問わず)
    - クォーテーションの対応: "" と '' (行ごと)
    """
    bracket_map = {
        '(': ')',
        '[': ']',
        '{': '}'
    }
    open_brackets = bracket_map.keys()
    close_brackets = bracket_map.values()
    
    bracket_stack = []
    
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                in_double_quotes = False
                in_single_quotes = False
                prev_char = ''

                for char_num, char in enumerate(line, 1):
                    # --- エスケープ文字の処理 ---
                    if prev_char == '\\':
                        prev_char = char
                        continue

                    # --- クォーテーションのチェック (トグル方式) ---
                    if char == '"' and not in_single_quotes:
                        in_double_quotes = not in_double_quotes
                    
                    if char == "'" and not in_double_quotes:
                        in_single_quotes = not in_single_quotes

                    # 開き括弧の場合
                    if char in open_brackets:
                        bracket_stack.append({'char': char, 'line': line_num, 'col': char_num})
                    
                    # 閉じ括弧の場合
                    elif char in close_brackets:
                        if not bracket_stack:
                            print(f"エラー: {line_num}行目 {char_num}文字目で、対応する開き括弧のない閉じ括弧 '{char}' が見つかりました。")
                            return False
                        
                        last_open_bracket = bracket_stack.pop()
                        
                        if bracket_map[last_open_bracket['char']] != char:
                            print(f"エラー: {line_num}行目 {char_num}文字目で括弧の不一致が見つかりました。")
                            print(f"  -> '{last_open_bracket['char']}' (at line {last_open_bracket['line']}, col {last_open_bracket['col']}) が '{char}' で閉じられています。")
                            return False
                    
                    prev_char = char
                
                # 行末でのクォートチェック
                if in_double_quotes:
                    print(f"エラー: {line_num}行目でダブルクォート '\"' が閉じられていません。")
                    return False
                if in_single_quotes:
                    print(f"エラー: {line_num}行目でシングルクォート ''' が閉じられていません。")
                    return False

    except FileNotFoundError:
        print(f"エラー: ファイル '{filename}' が見つかりません。")
        return False
    except Exception as e:
        print(f"エラー: ファイル読み込み中に問題が発生しました: {e}")
        return False

    # ファイル末尾での括弧チェック
    if bracket_stack:
        last_open_bracket = bracket_stack[-1]
        print(f"エラー: {last_open_bracket['line']}行目 {last_open_bracket['col']}文字目の開き括弧 '{last_open_bracket['char']}' が閉じられていません。")
        return False

    print("OK: すべての括弧とクォーテーションは正しく対応しています。")
    return True

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("使い方: ./bracket_checker.py <ファイル名>")
        sys.exit(1)
        
    target_file = sys.argv[1]
    
    if not check_bracket(target_file):
        sys.exit(1)
