import requests


# Создать пользователя (если ещё нет)
respons = requests.post('http://127.0.0.1:5000/user',
                        json={'name': 'Юля', 'password': '12345678'})

# получить пользователя
# respons = requests.get('http://127.0.0.1:5000/user/1')
 
# обновить данные пользователя 
# respons = requests.patch('http://127.0.0.1:5000/user/3',
#                         json={'name': 'уже не гена'})

# удалить пользователя
# respons = requests.delete('http://127.0.0.1:5000/user/3')

###############################################################
# Создать объявление
# respons = requests.post('http://127.0.0.1:5000/ad', json={
#     'title': 'куплю ноутбук',
#     'description': 'любой',
#     'owner_id': 1
# })

# Получить
# respons = requests.get('http://127.0.0.1:5000/ad/2')

# Обновить
# respons = requests.patch('http://127.0.0.1:5000/ad/2', json={
#     'title': 'СРОЧНО продам MacBook!'
# })

# # Удалить
# respons = requests.delete('http://127.0.0.1:5000/ad/1')
print(respons.text)
print(respons.status_code)