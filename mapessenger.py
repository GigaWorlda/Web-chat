from flask import Flask, render_template
from flask_socketio import SocketIO, emit, join_room, leave_room

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
socketio = SocketIO(app)

# Хранилище сообщений (в памяти, для продакшена используйте БД)
messages = []

@app.route('/')
def index():
    return render_template('index.html')

@socketio.on('connect')
def handle_connect():
    print(f'Клиент подключился: {request.sid}')
    # Отправляем историю сообщений новому клиенту
    emit('message_history', messages)

@socketio.on('send_message')
def handle_message(data):
    username = data.get('username', 'Аноним')
    message = data.get('message', '')
    
    # Сохраняем сообщение
    msg_data = {
        'username': username,
        'message': message,
        'timestamp': datetime.now().strftime('%H:%M:%S')
    }
    messages.append(msg_data)
    
    # Ограничиваем историю последними 100 сообщениями
    if len(messages) > 100:
        messages.pop(0)
    
    # Распространяем сообщение всем клиентам
    emit('new_message', msg_data, broadcast=True)

@socketio.on('join_room')
def on_join(data):
    username = data['username']
    room = data['room']
    join_room(room)
    emit('status', {'msg': f'{username} присоединился к комнате {room}'}, room=room)

@socketio.on('leave_room')
def on_leave(data):
    username = data['username']
    room = data['room']
    leave_room(room)
    emit('status', {'msg': f'{username} покинул комнату {room}'}, room=room)

if __name__ == '__main__':
    from datetime import datetime
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)
