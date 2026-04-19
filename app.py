from flask import Flask, render_template, request
from repository.payment_repository import process_payment
from db_config import get_db_connection

app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def payment():
    message = ""
    transactions = []

    if request.method == 'POST':
        try:
            user_id = int(request.form['user_id'])
            merchant_id = int(request.form['merchant_id'])
            amount = float(request.form['amount'])

            if amount <= 0:
                message = "❌ Amount must be greater than zero."
            else:
                message = process_payment(user_id, merchant_id, amount)

        except (KeyError, ValueError):
            message = "❌ Invalid input."

    # 🔽 Fetch transaction history
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM transactions ORDER BY created_at DESC")
    transactions = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template('payment.html', message=message, transactions=transactions)


# ✅ ALWAYS keep this at the bottom
if __name__ == '__main__':
    app.run(debug=True)
