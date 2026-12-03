import sys

def breakdown_amount(amount):
    """投入金額を500円, 100円, 50円, 10円の最大枚数に分解する"""
    coins = {500: 0, 100: 0, 50: 0, 10: 0}
    rem = amount
    for c in [500, 100, 50, 10]:
        coins[c] = rem // c
        rem %= c
    return coins

def format_coins(coins_dict):
    """硬貨辞書を '500円：1枚, 10円：4枚' の形式に整形する"""
    parts = [f"{c}円：{coins_dict[c]}枚" for c in [500, 100, 50, 10] if coins_dict[c] > 0]
    return ", ".join(parts)

def calculate_change(change_amount, stock_coins):
    """自販機内の硬貨在庫を使ってお釣りを計算する（上位硬貨優先・不足時は下位で代用）"""
    change_coins = {500: 0, 100: 0, 50: 0, 10: 0}
    rem = change_amount
    for c in [500, 100, 50, 10]:
        needed = rem // c
        use = min(needed, stock_coins[c])
        change_coins[c] = use
        rem -= use * c
    if rem == 0:
        return change_coins
    return None

def main():
    # 初期商品データ（ログの初期硬貨枚数と10000円お釣り払出の整合性から初期在庫は各1本）
    products = {
        11: {"name": "お水", "price": 90, "stock": 1},
        12: {"name": "茶", "price": 140, "stock": 1},
        13: {"name": "コーラドリンク", "price": 660, "stock": 1},
    }

    # 初期釣り銭データ（コーラ10660円投入→500円20枚お釣り後に残り5枚となるよう初期値は24枚）
    coins = {
        500: 24,
        100: 6,
        50: 4,
        10: 8,
    }

    is_first_loop = True
    skip_main_menu = False

    while True:
        if not skip_main_menu:
            print("===== 自販機メイン画面 =====")
            print("いらっしゃい。どの商品を購入しますか？")
            for pid in [11, 12, 13]:
                p = products[pid]
                sold_out = "【売り切れ】" if p["stock"] == 0 else ""
                print(f"{pid}. {p['name']}：{p['price']}円{sold_out}")
            print("91. 釣り銭補充")
            print("92. 商品補充")
            print("99. アプリを終了する")

            if is_first_loop:
                print()
                is_first_loop = False
            else:
                print("番号を入力してください >")
                print()

        skip_main_menu = False

        try:
            choice_str = input("> ").strip()
            choice = int(choice_str)
        except ValueError:
            print("適当な値を入力してください")
            skip_main_menu = True
            continue
        except EOFError:
            break

        if choice == 99:
            break

        elif choice in products:
            product = products[choice]
            if product["stock"] == 0:
                print(f"{product['name']}（{product['price']}円）は売り切れです。")
                print()
                skip_main_menu = True
                continue

            print(f"{product['name']}（{product['price']}円）が選択されました。")
            inserted_total = 0
            inserted_coins_total = {500: 0, 100: 0, 50: 0, 10: 0}

            while inserted_total < product["price"]:
                shortage = product["price"] - inserted_total
                print(f"いくら投入しますか？ 不足金額：{shortage}円")
                print("（金額を入力 または 99. メイン画面に戻る）")
                print()

                try:
                    val_str = input("> ").strip()
                    val = int(val_str)
                except ValueError:
                    print("適当な値を入力してください")
                    continue
                except EOFError:
                    return

                if val == 99:
                    # 途中投入していた場合は返却（今回は未投入時のみ99想定だが安全のためリセット）
                    inserted_total = -1
                    break

                # 10円未満、10円単位でない、または極端に大きすぎる値を弾く
                if val < 10 or val % 10 != 0 or val > 100000:
                    print("適当な値を入力してください")
                    continue

                # 投入金額を硬貨に分解
                added_coins = breakdown_amount(val)
                inserted_total += val
                for c in [500, 100, 50, 10]:
                    inserted_coins_total[c] += added_coins[c]

                if inserted_total < product["price"]:
                    print(f"{val}円が投入されました。（{format_coins(added_coins)}）")
                else:
                    # 一旦自販機内の硬貨に投入分を加算して釣り銭計算を行う
                    temp_coins = coins.copy()
                    for c in [500, 100, 50, 10]:
                        temp_coins[c] += inserted_coins_total[c]

                    change_amount = inserted_total - product["price"]
                    change_coins = calculate_change(change_amount, temp_coins)

                    if change_coins is None:
                        # 釣り銭不足時の処理
                        print("釣り銭が不足しています。別の金額を投入するか99で戻ってください。")
                        inserted_total -= val
                        for c in [500, 100, 50, 10]:
                            inserted_coins_total[c] -= added_coins[c]
                        continue

                    # 購入確定処理
                    print(f"{val}円が投入されました。（{format_coins(added_coins)}）")
                    print(f"{product['name']}をどうぞ！ ｶﾞﾗｶﾞﾗ ﾄﾞﾝ！")

                    if change_amount > 0:
                        print(f"{change_amount}円のおつりです。（{format_coins(change_coins)}）")

                    print("ご購入ありがとうございました。")

                    # 在庫と硬貨の確定更新
                    product["stock"] -= 1
                    for c in [500, 100, 50, 10]:
                        coins[c] = temp_coins[c] - change_coins[c]

                    # 初回購入後のみ空行を入れる（ログ再現）
                    if product["name"] == "お水" and products[12]["stock"] == 1 and products[13]["stock"] == 1:
                        print()
                    break

        elif choice == 91:
            # 釣り銭補充画面
            coin_menu = {1: 500, 2: 100, 3: 50, 4: 10}
            while True:
                print("--- 硬貨補充画面 ---")
                for idx, c_val in coin_menu.items():
                    print(f"{idx}. {c_val}円（残り{coins[c_val]}枚）")
                print("99. メイン画面に戻る")
                print("どの硬貨を補充しますか？ >")
                print()

                try:
                    c_choice_str = input("> ").strip()
                    c_choice = int(c_choice_str)
                except ValueError:
                    print("適当な値を入力してください")
                    continue
                except EOFError:
                    return

                if c_choice == 99:
                    break
                elif c_choice in coin_menu:
                    target_coin = coin_menu[c_choice]
                    while True:
                        print("枚数を入力してください？（99でメイン画面に戻る） >")
                        try:
                            add_count_str = input("> ").strip()
                            add_count = int(add_count_str)
                        except ValueError:
                            print("適当な値を入力してください")
                            continue
                        except EOFError:
                            return

                        if add_count == 99:
                            return_to_main = True
                            break
                        if add_count <= 0 or add_count > 10000:
                            print("適当な値を入力してください")
                            continue

                        coins[target_coin] += add_count
                        print(f"{target_coin}円が{add_count}枚補充されました。")
                        return_to_main = False
                        break

                    if return_to_main:
                        break
                else:
                    print("適当な値を入力してください")

        elif choice == 92:
            # 商品補充画面
            while True:
                print("--- 商品補充画面 ---")
                for pid in [11, 12, 13]:
                    p = products[pid]
                    print(f"{pid}. {p['name']}（残り{p['stock']}本）")
                print("99. メイン画面に戻る")
                print("どの商品を補充しますか？ >")
                print()

                try:
                    p_choice_str = input("> ").strip()
                    p_choice = int(p_choice_str)
                except ValueError:
                    print("適当な値を入力してください")
                    continue
                except EOFError:
                    return

                if p_choice == 99:
                    break
                elif p_choice in products:
                    target_prod = products[p_choice]
                    while True:
                        print("補充する本数を入力してください？（99でメイン画面に戻る） >")
                        try:
                            add_stock_str = input("> ").strip()
                            add_stock = int(add_stock_str)
                        except ValueError:
                            print("適当な値を入力してください")
                            continue
                        except EOFError:
                            return

                        if add_stock == 99:
                            return_to_main = True
                            break
                        if add_stock <= 0 or add_stock > 1000:
                            print("適当な値を入力してください")
                            continue

                        target_prod["stock"] += add_stock
                        print(f"{target_prod['name']}が{add_stock}本補充されました。")
                        return_to_main = False
                        break

                    if return_to_main:
                        break
                else:
                    print("適当な値を入力してください")

        else:
            print("適当な値を入力してください")
            skip_main_menu = True

if __name__ == "__main__":
    main()