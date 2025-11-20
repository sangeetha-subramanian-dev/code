import redis
import psycopg2
import json
import time

redisClient = redis.Redis(host='localhost', port=6379, decode_responses=True)

pgConn = psycopg2.connect(
    dbname = "redis_demo",
    user = "sangeetha",
    host = "localhost"
)

pgCursor = pgConn.cursor()

DEFAULT_EXPIRATION = 60

def get_user_from_db(user_id):
    pgCursor.execute("SELECT id, name, email FROM users WHERE id = %s", (user_id,))
    row = pgCursor.fetchone()
    if not row:
        return None
    user = {"id": row[0], "name": row[1], "email": row[2]}
    return user
        


def get_user(user_id):
    cache_key = f"user:{user_id}"
    cached = redisClient.get(cache_key)

    if cached:
        start_cache = time.perf_counter()
        print(f"Cache hit for {cache_key}")
        end_cache = time.perf_counter()
        cache_time = end_cache - start_cache
        print(f"Cache Time : {cache_time:.6f} seconds")
        return json.loads(cached)
        
    
    print(f"Cache miss for {cache_key}")
    start_db = time.perf_counter()
    user = get_user_from_db(user_id)
    end_db = time.perf_counter()
    db_time = end_db - start_db
    print(f"DB Time : {db_time:.6f} seconds")

    if user:
        redisClient.setex(cache_key, DEFAULT_EXPIRATION, json.dumps(user))
    return user

for i in range(3):
    user=get_user(1)
    print(user) 
    time.sleep(2)

pgCursor.close()
pgConn.close()
