from flask import Flask, request, redirect, session
from datetime import datetime

app = Flask(__name__)
app.secret_key = "secret123"

START_BALANCE = 100000

STYLE = """
<style>
body{
    margin:0;
    font-family:'Segoe UI',sans-serif;
    background: linear-gradient(135deg,#0f2027,#203a43,#2c5364);
    min-height:100vh;
    display:flex;
    align-items:center;
    justify-content:center;
}
.card{
    background:#fff;
    width:430px;
    padding:28px;
    border-radius:18px;
    box-shadow:0 18px 40px rgba(0,0,0,0.35);
}
h2{text-align:center;}
.subtitle{text-align:center;color:#666;font-size:14px;}
input{
    width:100%;
    padding:12px;
    margin:10px 0;
    border-radius:10px;
    border:1px solid #ccc;
    font-size:16px;
}
button{
    width:100%;
    padding:12px;
    margin-top:10px;
    border:none;
    border-radius:10px;
    background:#0f62fe;
    color:#fff;
    font-size:16px;
    cursor:pointer;
}
button:hover{background:#0043ce;}
.secondary{background:#e5e5e5;color:#333;}
.balance{
    font-size:30px;
    color:#0f62fe;
    text-align:center;
    margin:15px 0;
}
.history{
    max-height:260px;
    overflow-y:auto;
    margin-top:15px;
}
.txn{
    display:flex;
    justify-content:space-between;
    padding:8px 0;
    border-bottom:1px solid #eee;
    font-size:14px;
}
.credit{color:#2ecc71;}
.debit{color:#e74c3c;}
.check{
    width:70px;height:70px;
    border-radius:50%;
    background:#2ecc71;
    color:white;
    font-size:36px;
    line-height:70px;
    text-align:center;
    margin:10px auto;
    display:none;
}
.show{display:block;animation:pop .4s;}
@keyframes pop{from{transform:scale(.5)}to{transform:scale(1)}}
</style>

<script>
function success(){
    document.getElementById("tick").classList.add("show");
    document.getElementById("sound").play();
}
function error(){
    alert("❌ Insufficient Balance");
}
</script>
"""

@app.route("/", methods=["GET","POST"])
def login():
    if request.method == "POST":
        session["user"] = request.form["username"]
        session["balance"] = START_BALANCE
        session["history"] = []
        return redirect("/dashboard")

    return f"""
    <html><head><title>Login</title>{STYLE}</head>
    <body>
    <div class="card">
        <h2>🏦 Secure Bank</h2>
        <div class="subtitle">Login to continue</div>
        <form method="post">
            <input name="username" placeholder="Enter Username" required>
            <button>Login</button>
        </form>
    </div>
    </body></html>
    """

@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/")

    recent = ""
    for h in reversed(session["history"][-3:]):
        cls = "credit" if h["type"] == "CREDIT" else "debit"
        sign = "+" if h["type"] == "CREDIT" else "-"
        recent += f"""
        <div class="txn">
            <span>{h['time']} ({h['type']})</span>
            <span class="{cls}">{sign}₹{h['amount']}</span>
        </div>"""

    return f"""
    <html><head><title>Dashboard</title>{STYLE}</head>
    <body>
    <div class="card">
        <h2>👋 {session['user']}</h2>
        <div class="balance">₹ {session['balance']}</div>

        <a href="/add"><button>➕ Add Money</button></a>
        <a href="/pay"><button>➖ Pay Money</button></a>
        <a href="/history"><button class="secondary">📜 View All Transactions</button></a>
        <a href="/logout"><button class="secondary">Logout</button></a>

        <h3 style="margin-top:15px;">Recent Transactions</h3>
        <div class="history">{recent or "<p>No transactions yet</p>"}</div>
    </div>
    </body></html>
    """

@app.route("/add", methods=["GET","POST"])
def add_money():
    if "user" not in session:
        return redirect("/")

    success = False

    if request.method == "POST":
        amt = int(request.form["amount"])
        session["balance"] += amt
        session["history"].append({
            "type":"CREDIT",
            "amount":amt,
            "time":datetime.now().strftime("%d %b %Y %H:%M")
        })
        success = True

    return f"""
    <html><head><title>Add Money</title>{STYLE}</head>
    <body onload="{'success()' if success else ''}">
    <audio id="sound">
      <source src="https://actions.google.com/sounds/v1/cartoon/clang_and_wobble.ogg">
    </audio>

    <div class="card">
        <h2>➕ Add Money</h2>
        <div class="balance">₹ {session['balance']}</div>
        <div id="tick" class="check">✔</div>

        <form method="post">
            <input type="number" name="amount" placeholder="Enter Amount" required>
            <button>Add Money</button>
        </form>

        <a href="/dashboard"><button class="secondary">⬅ Home</button></a>
    </div>
    </body></html>
    """

@app.route("/pay", methods=["GET","POST"])
def pay():
    if "user" not in session:
        return redirect("/")

    success = error = False

    if request.method == "POST":
        amt = int(request.form["amount"])
        if amt <= session["balance"]:
            session["balance"] -= amt
            session["history"].append({
                "type":"DEBIT",
                "amount":amt,
                "time":datetime.now().strftime("%d %b %Y %H:%M")
            })
            success = True
        else:
            error = True

    return f"""
    <html><head><title>Pay Money</title>{STYLE}</head>
    <body onload="{'success()' if success else 'error()' if error else ''}">
    <audio id="sound">
      <source src="https://actions.google.com/sounds/v1/cartoon/clang_and_wobble.ogg">
    </audio>

    <div class="card">
        <h2>➖ Pay Money</h2>
        <div class="balance">₹ {session['balance']}</div>
        <div id="tick" class="check">✔</div>

        <form method="post">
            <input type="number" name="amount" placeholder="Enter Amount" required>
            <button>Pay Now</button>
        </form>

        <a href="/dashboard"><button class="secondary">⬅ Home</button></a>
    </div>
    </body></html>
    """

@app.route("/history")
def history():
    if "user" not in session:
        return redirect("/")

    rows=""
    for h in reversed(session["history"]):
        cls = "credit" if h["type"]=="CREDIT" else "debit"
        sign = "+" if h["type"]=="CREDIT" else "-"
        rows+=f"""
        <div class="txn">
            <span>{h['time']} ({h['type']})</span>
            <span class="{cls}">{sign}₹{h['amount']}</span>
        </div>"""

    return f"""
    <html><head><title>Transaction History</title>{STYLE}</head>
    <body>
    <div class="card">
        <h2>📜 Transaction History</h2>
        <div class="history">{rows or "<p>No transactions yet</p>"}</div>
        <a href="/dashboard"><button class="secondary">⬅ Back</button></a>
    </div>
    </body></html>
    """

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)
