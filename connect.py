import os

import asyncpg
from dotenv import load_dotenv

load_dotenv()


async def connection():
    return await asyncpg.connect(
        user="postgres",
        database="bookbot",
        password=os.getenv("PASSWORD_DB"),
        host="localhost",
        port=5432,
    )

async def create_table():
    con = await connection()
    await con.execute("""
    create table if not exists users(
        telegram_id varchar(100) primary key,
        username varchar(100),
        full_name varchar(150)
    );
    create table if not exists authors(
        id serial primary key,
        name varchar(100)
    );
    create table if not exists categories(
        id serial primary key,
        name varchar(100)
    );
    create table if not exists books(
        id serial primary key,
        title varchar(200),
        author_id int references authors(id),
        category_id int references categories(id)
    );
    """)
    await con.close()