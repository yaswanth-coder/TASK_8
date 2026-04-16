from flask import Flask, render_template, request
from repository.payment_repository import process_payment

app = Flask(__name__)

@app.route('/payment', methods=['GET', 'POST'])
def payment():
    message = ""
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
            message = "❌ Invalid input. Please check all fields."
        except Exception as e:
            message = f"❌ Payment failed: {str(e)}"

    return render_template('payment.html', message=message)

if __name__ == '__main__':
    app.run(debug=False)  # Set to False in production