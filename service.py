from connect import *
import asyncpg


async def get_user(telegram_id):
    try:
        con = await connection()
        get_user = await con.fetchrow(
            """
            select * from users
            where telegram_id = $1
            """, str(telegram_id)
        )
        return get_user
    except Exception as error:
            print (f"Error during getting user {error}")

async def add_user(telegram_id, username, full_name):
    con = await connection()
    try:
        await con.execute(
            """
            insert into users(username, full_name, telegram_id)
            values ($1, $2, $3)
            """,
            username, full_name, str(telegram_id)
        )
        return True
    except Exception as error:
        print(f"Error during adding user {error}")
        return False
    finally:
        await con.close()

async def add_transaction(telegram_id, type, amount, comment):
    telegram_id = str(telegram_id)
    try:
        con = await connection()
        await con.execute(
            "insert into transactions(telegram_id, type, amount, comment) values ($1, $2, $3, $4)",
            telegram_id, type, amount, comment
        )
        return True
    except Exception as error:
        print(f"Error during adding transaction {error}")
        return False
    finally:
        await con.close()

async def get_history(telegram_id):
    telegram_id = str(telegram_id)
    try:
        con = await connection()
        return await con.fetch(
            "select * from transactions where telegram_id = $1 order by id desc limit 10",
            str(telegram_id)
        )
    except Exception as error:
        print(f"Error during getting history {error}")
        return []
    finally:
        await con.close()

async def get_balance(telegram_id):
    telegram_id = str(telegram_id)
    try:
        con = await connection()
        rows = await con.fetch("select type, amount from transactions where telegram_id = $1", telegram_id)
        balance = 0
        for row in rows:
            if row["type"] == "deposit":
                balance += row["amount"]
            else:
                balance -= row["amount"]
        return balance
    except Exception as error:
        print(f"Error during getting balance {error}")
        return 0
    finally:
        await con.close()

async def add_goal(telegram_id, type, amount, title):
    telegram_id = str(telegram_id)
    try:
        con = await connection()
        await con.execute(
            "insert into goals(telegram_id, type, amount, title) values ($1, $2, $3, $4)",
            str(telegram_id), type, amount, title
        )
        return True
    except Exception as error:
        print(f"Error during adding goal {error}")
        return False
    finally:
        await con.close()

async def get_goals(telegram_id):
    telegram_id = str(telegram_id)
    try:
        con = await connection()
        return await con.fetch("select * from goals where telegram_id = $1 order by id", (telegram_id))
    except Exception as error:
        print(f"Error during getting goals {error}")
        return []
    finally:
        await con.close()

async def get_goal(goal_id, telegram_id):
    telegram_id = str(telegram_id)
    try:
        con = await connection()
        return await con.fetchrow(
            "select * from goals where id = $1 and telegram_id = $2",
            goal_id, telegram_id
        )
    except Exception as error:
        print(f"Error during getting goal {error}")
    finally:
        await con.close()

async def update_goal(goal_id, amount):
    try:
        con = await connection()
        await con.execute("update goals set paid = paid + $1 where id = $2", amount, goal_id)
        return True
    except Exception as error:
        print(f"Error during updating goal {error}")
        return False
    finally:
        await con.close()




