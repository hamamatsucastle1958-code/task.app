from flask import Flask, render_template, request, redirect
# Flask：アプリ作成(9行目)                       # render_template：Jinja2でHTMLを処理して画面表示(43行目)
# request：ブラウザから送られてきた情報のかたまり  # redirect：別のURLへ移動させる（56,67行目）

import sqlite3  # 超軽量データベース(SQLite)を使うためのライブラリ
                # sqlite3 = ファイル操作係、SQLite = 書庫(DB)、tasks.db = ファイル1冊


# このファイルを起点にしたFlaskアプリを作る
app = Flask(__name__)  # Flask()：アプリ作成(ナビアプリ)、__name__：起点情報(現在地)


#【DB接続】 
# SQLiteを使いやすくするための仕込み
# tasks.dbに接続 → 取得データの形式変更、辞書として扱う → 使える状態で返す
def get_db_connection():                # DB接続用の関数「DBに接続する時は必ずこれを使う」という設計
    conn = sqlite3.connect("tasks.db")  # SQLiteとtasks.dbをconn(接続)
    conn.row_factory = sqlite3.Row      # 取得したデータを辞書形式に変更して扱えるようにする
    return conn                         # 設定済みのDB接続を返す


# アプリ起動時にデータベースとテーブルを準備する初期化処理（何回実行しても安全になる）
# DBに接続 → tasksテーブルがなければ作る → 変更を保存 → 接続を閉じる
def init_db():                  # DB初期化専用の関数
    conn = get_db_connection()  # 設定済み(9行目)のDBに接続
    conn.execute("""           
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT, 
            title TEXT NOT NULL
        )
    """)                        # もしtasksテーブル(tasks.dbの中にある表)が無ければ作る、すでにあったら何もしない
    conn.commit()               # CREATE TABLEはDBを書き換える操作、commit()しないと反映されない。INSERT/DELETE/CREATEは必ずcommit
    conn.close()                # 接続を閉じる(同時接続トラブル防止のため)


# 【画面処理】
# URLにアクセス → DBからtasksテーブルを取得 → tasksをHTMLに渡す → ブラウザに一覧表示
@app.route("/")                                             # このURLにアクセスされたら、次の関数を実行する
def index():
    conn = get_db_connection()
    tasks = conn.execute("SELECT * FROM tasks").fetchall()  # タスクを全部取り出しす
    # execute()：SQLをDBに送る、SELECT*FROM tasks:tasksテーブルの全データを取得、fetchall()：結果をすべて取り出す
    conn.close()
    return render_template("index.html", tasks = tasks)     # tasksをHTMLに渡してブラウザに返す(Jinja2)


#【追加処理（画面に入力してデータ追加）】
# htmlからデータを受取 → DBに接続 → タスクを1件追加 → 保存 → 接続を閉じる → 画面に戻す
@app.route("/add", methods = ["POST"]) # /add（URL）にPOSTでアクセスされた時だけ下の関数を実行
def add_task():                        
    title = request.form["title"]      # HTMLの13行目からデータを受け取る
    conn = get_db_connection()
    conn.execute("INSERT INTO tasks (title) VALUES (?)", (title,))  # データを追加、VALUES(?)：これから渡す値(?)を入れる、?の数 = タプルの要素数
    conn.commit()
    conn.close()
    return redirect("/")               # 画面を更新するためトップページに戻す(二重送信防止)


#【削除処理】
# URLからIDを受取 → DBに接続 → 指定IDタスクを削除 → 保存 → 接続を閉じる → 画面に戻す
@app.route("/delete/<int:task_id>", methods = ["POST"])         # 削除用URLの一部から整数として受け取る
def delete_task(task_id):                                       # 削除対象のタスクIDを受け取って削除処理を行う関数を定義する
    conn = get_db_connection()
    conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))  # tasks(テーブル)からタスクID(数値)の行を削除せよ
    conn.commit()
    conn.close()
    return redirect("/")


#【起動】
# このファイルが直接実行されたときだけDB初期化とサーバー起動を行う
if __name__ == "__main__":  # __name__：特別な変数、__main__：実行中の本体
    init_db()               # DBとテーブルの準備、起動前の下準備
    app.run(debug = False)   # Flaskサーバー起動、開発用モード


