from flask import Flask, request, jsonify, abort
import os
import uuid

"""
Build: 
  npm run build
Run application: 
  npm start 
Run tests: 
  npm test
"""

app = Flask(__name__)

# Store presentations in memory
# Alternative could be to store in a JSON file or database for persistent storage.
presentations = {}


# Flask endpoints: 
# 1. GET /ping
# 2. POST /presentations
# 3. PUT /presentations/{presentation_id}/polls/current
# 4. GET /presentations/{presentation_id}/polls/current

@app.route('/ping', methods=['GET'])
def ping():
    return "The service is up and running", 200


@app.route('/presentations', methods=['POST'])
def create_presentation():
    # Flask sends 405 automatically if method is not allowed. 

    # 415 request not JSON format: 
    if not request.is_json:
        return "Specified content type not allowed.", 415
    
    data = request.get_json(silent=True)
    if not data or 'polls' not in data:
        return "Mandatory body parameters missing or have incorrect type.", 400
    
    polls = data.get('polls')
    if not isinstance(polls, list) or len(polls) == 0:
        return "Mandatory body parameters missing or have incorrect type.", 400
    

    stored_polls = []
    for p in polls:
        # Body parameter validation: 
        if not isinstance(p, dict) or 'question' not in p or 'options' not in p:
            return "Mandatory body parameters missing or have incorrect type.", 400
        if not isinstance(p.get('options'), list) or len(p.get('options')) == 0:
            return "Mandatory body parameters missing or have incorrect type.", 400

        poll_id = uuid.uuid4().hex
        stored_polls.append({
            'poll_id': poll_id,
            'question': p['question'],
            'options': p['options'],
        })

    # Generate random UUID (32-character hex string)
    presentation_id = uuid.uuid4().hex
    presentations[presentation_id] = {
        'presentation_id': presentation_id,
        'polls': stored_polls,
        # current_poll_index starts at 0 (first poll). PUT increments the index.
        'current_poll_index': 0
    }

    # Use jsonify to serialize python objects to JSON and return a Flask RESPONSE.
    return jsonify({'presentation_id': presentation_id}), 201


@app.route('/presentations/<presentation_id>/polls/current', methods=['PUT'])
def next_poll(presentation_id):
    presentation = presentations.get(presentation_id)
    if not presentation:
        return "No presentation found", 404
        # Suggested alternative: 
        # abort(404)

    # Go to next poll if possible, else return 409
    idx = presentation['current_poll_index']
    if idx + 1 < len(presentation['polls']):
        presentation['current_poll_index'] = idx + 1
    else:
        presentation['current_poll_index'] = idx + 1
        return "The presentation ran out of polls.", 409

    poll = presentation['polls'][presentation['current_poll_index']]

    # Build response content
    res_content = {
        'poll_id': poll['poll_id'],
        'question': poll['question'],
        'options': poll['options']
    }
    return jsonify(res_content), 200


@app.route('/presentations/<presentation_id>/polls/current', methods=['GET'])
def get_current_poll(presentation_id):
    presentation = presentations.get(presentation_id)
    if not presentation:
        return "No presentation found", 404
    
    # 409: There are no polls currently displayed
    if presentation['current_poll_index'] >= len(presentation['polls']):
        return "There are no polls currently displayed.", 409

    poll = presentation['polls'][presentation['current_poll_index']]
    res_content = {
        'poll_id': poll['poll_id'],
        'question': poll['question'],
        'options': poll['options']
    }
    return jsonify(res_content), 200

@app.route('/presentaions/<id>', methods=['POST'])
def delete_presentation(id):
    if id not in presentations:
        return "No presentation found", 404
    del presentations[id]
    return "Presentation deleted", 200


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)

