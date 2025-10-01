from flask import Flask, jsonify, request
from flask.views import MethodView
from models import Session, User, Advertisement
from sqlalchemy.exc import IntegrityError
from errors import HttpError
from schema import (CreateUserRequest, UpdateUserRequest, validate,
                    CreateAdvertisementRequest, UpdateAdvertisementRequest)
from flask_bcrypt import Bcrypt


app = Flask('app')
bcrypt= Bcrypt(app)


def hash_password(password: str) -> str:
    password = password.encode()
    password = bcrypt.generate_password_hash(password)
    password = password.decode()
    return password
    

@app.before_request
def before_request():
    session = Session()
    request.session = session
    

@app.after_request
def after_request(response):
    request.session.close()
    return response


@app.errorhandler(HttpError)
def error_handler(err: HttpError):
    http_response= jsonify({'error': err.message})
    http_response.status_code = err.status_code
    return http_response


def get_user_by_id(user_id: int) -> User:
    user = request.session.get(User, user_id)
    if user is None:
        raise HttpError(status_code= 404, message='Пользователь не найден')
    return user  


def get_advertisement_by_id(ad_id: int) -> Advertisement:
    ad = request.session.get(Advertisement, ad_id)
    if ad is None:
        raise HttpError(status_code=404, message='Объявление не найдено')
    return ad


def add_user(user: User) ->None:
    try:
        request.session.add(user)
        request.session.commit()
    except IntegrityError:
        raise HttpError(status_code= 409, message='Пользователь уже существует')
        

class UserView(MethodView):
    
    def get(self, user_id):
        user = get_user_by_id(user_id)
        return jsonify(user.json)
            
    def post(self):
        json_data = validate(CreateUserRequest, request.json) 
        user = User(name=json_data['name'],
                    password=hash_password(json_data['password']))
        add_user(user)
        return jsonify(user.id_json)
        
        
    def patch(self, user_id):
        json_data = validate(UpdateUserRequest, request.json)
        user = get_user_by_id(user_id)
        
        if 'name' in json_data:
            user.name = json_data['name']
            
        if 'password' in json_data:
            user.password = hash_password(json_data['password'])
        add_user(user)
        return jsonify(user.id_json)
            

    def delete(self, user_id: int):
        user = get_user_by_id(user_id)
        request.session.delete(user)
        request.session.commit()
        return jsonify({'massage': 'Пользователь удален'})
            

class AdvertisementView(MethodView):

    def get(self, ad_id: int):
        ad = get_advertisement_by_id(ad_id)
        return jsonify(ad.json)

    def post(self):
        json_data = validate(CreateAdvertisementRequest, request.json)
        
        # Проверяем, что пользователь существует
        owner = request.session.get(User, json_data['owner_id'])
        if owner is None:
            raise HttpError(status_code=400, message='Пользователь с таким ID не найден')

        ad = Advertisement(
            title=json_data['title'],
            description=json_data['description'],
            owner_id=json_data['owner_id']
        )
        try:
            request.session.add(ad)
            request.session.commit()
        except Exception as e:
            request.session.rollback()
            raise HttpError(status_code=500, message='Ошибка при создании объявления')
        
        return jsonify(ad.json), 201

    def patch(self, ad_id: int):
        json_data = validate(UpdateAdvertisementRequest, request.json)
        ad = get_advertisement_by_id(ad_id)

        if 'title' in json_data:
            ad.title = json_data['title']
        if 'description' in json_data:
            ad.description = json_data['description']

        try:
            request.session.add(ad)
            request.session.commit()
        except Exception:
            request.session.rollback()
            raise HttpError(status_code=500, message='Ошибка при обновлении объявления')
        
        return jsonify(ad.json)

    def delete(self, ad_id: int):
        ad = get_advertisement_by_id(ad_id)
        request.session.delete(ad)
        request.session.commit()
        return jsonify({'message': 'Объявление удалено'})



user_view = UserView.as_view('user_view')
ad_view = AdvertisementView.as_view('ad_view')

app.add_url_rule('/user/', view_func=user_view,methods=['POST'])

app.add_url_rule('/user/<int:user_id>', view_func=user_view, methods=['GET','PATCH', "DELETE"])

app.add_url_rule('/ad/', view_func=ad_view, methods=['POST'])

app.add_url_rule('/ad/<int:ad_id>', view_func=ad_view, methods=['GET', 'PATCH', 'DELETE'])

app.json.ensure_ascii = False

app.run(host='0.0.0.0', port=5000, debug=True)