"""Utility to add init data to redis db and optionally flush the db"""
import argparse
import json
import os
import redis
from redis.commands.json.path import Path

redis_host = os.getenv('REDIS_HOST','localhost')
redis_port = int(os.getenv('REDIS_PORT', '6379'))

pool = redis.ConnectionPool(
        host=redis_host,
        port=redis_port,
        decode_responses=True)

r = redis.Redis(connection_pool=pool)

parser = argparse.ArgumentParser()
parser.add_argument("--flushall", help="flush Redis database", action="store_true")
args = parser.parse_args()

if args.flushall:
    print("WARNING: Flushing db before adding init data")
    r.flushall()

with open('app_data.json', 'r', encoding='utf-8') as file:
    data = json.load(file)
    with r.pipeline() as pipe:
        for product in data['products']:
            default_key = f'demoshop_default:products:{product["product_id"]}'
            pipe.json().set(default_key, Path.root_path(), product)
        for review in data['reviews']:
            default_key = f'demoshop_default:reviews:{review["review_id"]}'
            pipe.json().set(default_key, Path.root_path(), review)

        for order in data['orders']:
            default_key = f'demoshop_default:orders:{order["order_id"]}'
            pipe.json().set(default_key, Path.root_path(), order)

        for orderitem in data['orderitems']:
            default_key = f'demoshop_default:orderitems:{orderitem["order_item_id"]}'
            pipe.json().set(default_key, Path.root_path(), orderitem)
        pipe.execute()
