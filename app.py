"""Web interface: pip install -r requirements.txt && python app.py
then open http://127.0.0.1:5000"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from datetime import date

from flask import Flask, flash, redirect, render_template_string, request, url_for

from library import Library, LibraryError

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "development-only-change-me")
lib = Library()


def seed() -> None:
    lib.add_book("9780262046305", "Introduction to Algorithms", "Cormen et al.", 2)
    lib.add_book("9780321573513", "Algorithms", "Sedgewick and Wayne", 1)
    lib.add_book("9781118290279", "Data Structures and Algorithms in Python", "Goodrich et al.")
    lib.add_book("9780134685991", "Effective Java", "Bloch")
    for mid, name in (("S001", "Asha"), ("S002", "Ben"), ("S003", "Chloe")):
        lib.add_member(mid, name)


PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>University Library</title>
<style>
:root{--bg:#f6f7f9;--card:#fff;--ink:#1b1f24;--mut:#667085;--acc:#2456d6;--bad:#b42318;--ok:#067647;--line:#e4e7ec}
@media(prefers-color-scheme:dark){:root{--bg:#0f1115;--card:#171a21;--ink:#e8eaee;--mut:#98a2b3;--acc:#7aa2ff;--bad:#ff8a80;--ok:#6ce9a6;--line:#2a2f3a}}
*{box-sizing:border-box}body{margin:0;font:15px/1.5 system-ui,sans-serif;background:var(--bg);color:var(--ink)}
header{padding:20px 24px;border-bottom:1px solid var(--line);background:var(--card)}
h1{margin:0;font-size:20px}h2{margin:0 0 12px;font-size:16px}
main{max-width:1000px;margin:0 auto;padding:20px;display:grid;gap:16px}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px;overflow-x:auto}
.row{display:flex;gap:8px;flex-wrap:wrap}input,select,button{font:inherit;padding:8px 10px;border-radius:8px;border:1px solid var(--line);background:var(--card);color:var(--ink)}
button{background:var(--acc);color:#fff;border:0;cursor:pointer}button.alt{background:transparent;color:var(--acc);border:1px solid var(--acc)}
table{width:100%;border-collapse:collapse}th,td{text-align:left;padding:8px;border-bottom:1px solid var(--line);white-space:nowrap}
th{color:var(--mut);font-weight:600;font-size:13px}.mut{color:var(--mut)}
.msg{padding:10px 14px;border-radius:8px;border:1px solid var(--line)}.msg.ok{color:var(--ok)}.msg.err{color:var(--bad)}
.pill{padding:2px 8px;border-radius:99px;border:1px solid var(--line);font-size:12px}
</style></head><body>
<header><h1>University Library</h1>
<div class="mut">Hash map lookup · AVL title search · merge-sorted lists · FIFO reservations</div></header>
<main>
{% for cat,m in messages %}<div class="msg {{cat}}">{{m}}</div>{% endfor %}

<section class="card"><h2>Catalogue</h2>
<form class="row" method="get">
<input name="q" value="{{q}}" placeholder="Title starts with…" aria-label="Title prefix">
<select name="sort" aria-label="Sort"><option value="title" {{'selected' if sort=='title'}}>Sort: title</option>
<option value="author" {{'selected' if sort=='author'}}>Sort: author</option>
<option value="available" {{'selected' if sort=='available'}}>Sort: availability</option></select>
<button>Search</button></form>
<table><tr><th>ISBN</th><th>Title</th><th>Author</th><th>Available</th><th>Waiting</th></tr>
{% for b in books %}<tr><td>{{b.isbn}}</td><td>{{b.title}}</td><td>{{b.author}}</td>
<td>{{b.available}}/{{b.total_copies}}</td><td>{{b.reservations|length}}</td></tr>
{% else %}<tr><td colspan="5" class="mut">No books found.</td></tr>{% endfor %}</table></section>

<section class="card"><h2>Circulation</h2>
<form class="row" method="post">
<select name="isbn" aria-label="Book">{% for b in all_books %}<option value="{{b.isbn}}">{{b.title}}</option>{% endfor %}</select>
<select name="member_id" aria-label="Member">{% for m in members %}<option value="{{m.member_id}}">{{m.member_id}} {{m.name}}</option>{% endfor %}</select>
<button formaction="{{url_for('borrow')}}">Borrow</button>
<button class="alt" formaction="{{url_for('return_')}}">Return</button>
<button class="alt" formaction="{{url_for('reserve')}}">Reserve</button></form></section>

<section class="card"><h2>Member loans</h2>
<table><tr><th>Member</th><th>ISBN</th><th>Due</th></tr>
{% for m in members %}{% for l in loans[m.member_id] %}<tr><td>{{m.member_id}} {{m.name}}</td><td>{{l.isbn}}</td>
<td>{{l.due_on}} {% if l.due_on < today %}<span class="pill" style="color:var(--bad)">overdue</span>{% endif %}</td></tr>{% endfor %}{% endfor %}
</table></section>

<section class="card"><h2>Overdue (oldest first)</h2>
<table><tr><th>Member</th><th>ISBN</th><th>Due</th></tr>
{% for l in overdue %}<tr><td>{{l.member_id}}</td><td>{{l.isbn}}</td><td>{{l.due_on}}</td></tr>
{% else %}<tr><td colspan="3" class="mut">Nothing overdue.</td></tr>{% endfor %}</table></section>

<section class="card"><h2>Add</h2>
<form class="row" method="post" action="{{url_for('add_book')}}">
<input name="isbn" placeholder="ISBN" required><input name="title" placeholder="Title" required>
<input name="author" placeholder="Author"><input name="copies" type="number" min="1" value="1" style="width:80px">
<button>Add book</button></form>
<form class="row" method="post" action="{{url_for('add_member')}}" style="margin-top:8px">
<input name="member_id" placeholder="Member ID" required><input name="name" placeholder="Name" required>
<button>Add member</button></form></section>
</main></body></html>"""


@app.get("/")
def index():
    q, sort = request.args.get("q", "").strip(), request.args.get("sort", "title")
    try:
        books = lib.search_title_prefix(q) if q else lib.list_books(sort)
    except LibraryError:
        books = lib.list_books("title")
    members = lib.list_members()
    from flask import get_flashed_messages
    return render_template_string(
        PAGE, books=books, all_books=lib.list_books("title"), members=members,
        loans={m.member_id: lib.loans_of(m.member_id) for m in members},
        overdue=lib.overdue(), today=date.today(), q=q, sort=sort,
        messages=get_flashed_messages(with_categories=True))


def _act(fn, ok_msg: str):
    try:
        fn()
        flash(ok_msg, "ok")
    except (LibraryError, ValueError) as err:
        flash(str(err), "err")
    return redirect(url_for("index"))


@app.post("/borrow")
def borrow():
    f = request.form
    return _act(lambda: lib.borrow(f["isbn"], f["member_id"]), "Book borrowed (due in 14 days).")


@app.post("/return")
def return_():
    f = request.form

    def go():
        nxt = lib.return_book(f["isbn"], f["member_id"])
        flash(f"Passed to {nxt.member_id} from the reservation queue." if nxt else "Book returned.", "ok")
    try:
        go()
    except LibraryError as err:
        flash(str(err), "err")
    return redirect(url_for("index"))


@app.post("/reserve")
def reserve():
    f = request.form
    try:
        pos = lib.reserve(f["isbn"], f["member_id"])
        flash(f"Reserved. Queue position {pos}.", "ok")
    except LibraryError as err:
        flash(str(err), "err")
    return redirect(url_for("index"))


@app.post("/add_book")
def add_book():
    f = request.form
    return _act(lambda: lib.add_book(f["isbn"].strip(), f["title"], f.get("author", ""),
                                     int(f.get("copies") or 1)), "Book added.")


@app.post("/add_member")
def add_member():
    f = request.form
    return _act(lambda: lib.add_member(f["member_id"].strip(), f["name"].strip()), "Member added.")


seed()

if __name__ == "__main__":
    app.run(debug=False)
