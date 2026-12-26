from connect import *
import asyncpg


async def execute(query, *args):
    try:
        con = await connection()
        result = await con.execute(query, *args)
        return result.split()[-1] != "0"
    except Exception as error:
        print(f"Error: {error}")
        return False
    finally:
        await con.close()

async def fetch(query, *args):
    try:
        con = await connection()
        return await con.fetch(query, *args)
    except Exception as error:
        print(f"Error: {error}")
        return []
    finally:
        await con.close()


async def get_user(telegram_id):
    return await fetch("select * from users where telegram_id = $1", str(telegram_id))


async def add_user(telegram_id, username, full_name):
    return await execute("insert into users values ($1, $2, $3)", str(telegram_id), username, full_name)


async def update_user(telegram_id, full_name):
    return await execute("update users set full_name = $1 where telegram_id = $2", full_name, str(telegram_id))


async def delete_user(telegram_id):
    return await execute("delete from users where telegram_id = $1", str(telegram_id))

async def add_author(name):
    return await execute("insert into authors(name) values ($1)", name)


async def get_authors():
    return await fetch("select * from authors order by id")


async def update_author(author_id, name):
    return await execute("update authors set name = $1 where id = $2", name, author_id)

async def delete_author(author_id):
    return await execute("delete from authors where id = $1", author_id)

async def add_category(name):
    return await execute("insert into categories(name) values ($1)", name)


async def get_categories():
    return await fetch("select * from categories order by id")


async def update_category(category_id, name):
    return await execute("update categories set name = $1 where id = $2", name, category_id)


async def delete_category(category_id):
    return await execute("delete from categories where id = $1", category_id)

async def add_book(title, author_id, category_id):
    return await execute(
        "insert into books(title, author_id, category_id) values ($1, $2, $3)",
        title, author_id, category_id
    )


async def get_books():
    return await fetch("""
        select books.id, books.title, authors.name as author, categories.name as category
        from books
        join authors on authors.id = books.author_id
        join categories on categories.id = books.category_id
        order by books.id
    """)


async def update_book(book_id, title, author_id, category_id):
    return await execute(
        "update books set title = $1, author_id = $2, category_id = $3 where id = $4",
        title, author_id, category_id, book_id
    )


async def delete_book(book_id):
    return await execute("delete from books where id = $1", book_id)
