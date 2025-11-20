from flask import Flask, request, jsonify
import redis
import json

app = Flask(__name__)

redisClient = redis.Redis(host='localhost', port=6379,db=0)

RATE_LIMIT = 5      #allowed requests
WINDOW_SIZE = 60    #seconds

def is_allowed(user_id):
    key = f"rate_limit:{user_id}"
    current_cnt = redisClient.get(key)

    if current_cnt is None:
        redisClient.set(key, 1, ex=WINDOW_SIZE)
        return True, RATE_LIMIT - 1
    else:
        current_cnt = int(current_cnt)
        if current_cnt < RATE_LIMIT:
            redisClient.incr(key)
            ttl = redisClient.ttl(key)
            return True, RATE_LIMIT-current_cnt-1
        else:
            ttl= redisClient.ttl(key)
            return False, ttl
        
@app.route('/api/test')

def api_test():
    user_id = request.args.get('user','anonymous')
    allowed, info = is_allowed(user_id)

    if allowed:
        return jsonify({
            "user" : user_id,
            "status" : "allowed",
            "remaining" : info
        })
    else:
        return jsonify({
            "user" : user_id,
            "status" : "blocked",
            "retry after seconds" : info
        }), 429
                

if __name__=="__main__":
    app.run(debug=True)