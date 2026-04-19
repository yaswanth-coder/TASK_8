from db_config import get_db_connection

def process_payment(user_id, merchant_id, amount):

    if amount <= 0:
        return "❌ Invalid amount. Must be greater than zero."

    conn = None
    cursor = None

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # 🔍 Check user
        cursor.execute(
            "SELECT balance FROM users WHERE user_id = %s FOR UPDATE",
            (user_id,)
        )
        user = cursor.fetchone()

        if user is None:
            return "❌ User not found."

        user_balance = float(user[0])

        if user_balance < amount:
            return f"❌ Insufficient balance. Available: {user_balance}"

        # 🔍 Check merchant
        cursor.execute(
            "SELECT balance FROM merchants WHERE merchant_id = %s",
            (merchant_id,)
        )
        merchant = cursor.fetchone()

        if merchant is None:
            return "❌ Merchant not found."

        # 💸 Deduct from user
        cursor.execute(
            "UPDATE users SET balance = balance - %s WHERE user_id = %s",
            (amount, user_id)
        )

        # 💰 Add to merchant
        cursor.execute(
            "UPDATE merchants SET balance = balance + %s WHERE merchant_id = %s",
            (amount, merchant_id)
        )

        # 📝 Insert transaction history
        cursor.execute(
            "INSERT INTO transactions (user_id, merchant_id, amount, status) VALUES (%s, %s, %s, %s)",
            (user_id, merchant_id, amount, "SUCCESS")
        )

        # 📊 Get updated balances
        cursor.execute("SELECT balance FROM users WHERE user_id = %s", (user_id,))
        new_user_balance = cursor.fetchone()[0]

        cursor.execute("SELECT balance FROM merchants WHERE merchant_id = %s", (merchant_id,))
        new_merchant_balance = cursor.fetchone()[0]

        conn.commit()

        return (
            f"✅ Payment successful.\n"
            f"User Balance: {new_user_balance}\n"
            f"Merchant Balance: {new_merchant_balance}"
        )

    except Exception as e:
        if conn:
            conn.rollback()

        # ❌ Save failed transaction
        if cursor:
            cursor.execute(
                "INSERT INTO transactions (user_id, merchant_id, amount, status) VALUES (%s, %s, %s, %s)",
                (user_id, merchant_id, amount, "FAILED")
            )
            conn.commit()

        return f"❌ Payment failed: {str(e)}"

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
