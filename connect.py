import os

import asyncpg
from dotenv import load_dotenv

load_dotenv()


async def connection():
    return await asyncpg.connect(
        user="postgres",
        database="finance_tracker2",
        password=os.getenv("PASSWORD_DB"),
        host="localhost",
        port=5432,
    )


async def create_table():
    con = await connection()
    try:
        await con.execute("""
        create table if not exists users(
            telegram_id varchar(100) primary key,
            username varchar(100),
            full_name varchar(150),
            created_at timestamp default now()
        );
        create table if not exists transactions(
            id serial primary key,
            telegram_id varchar(100) references users(telegram_id),
            type varchar(10) check (type in ('deposit', 'withdraw')),
            amount numeric(12,2) check (amount > 0),
            comment text,
            created_at timestamp default now()
        );
        create table if not exists goals(
            id serial primary key,
            telegram_id varchar(100) references users(telegram_id),
            type varchar(10) check (type in ('goal', 'debt')),
            title varchar(100),
            amount numeric(12,2) check (amount > 0),
            paid numeric(12,2) default 0
        );
        """)
    finally:
        await con.close()