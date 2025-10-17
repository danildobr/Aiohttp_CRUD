from models import init_orm, close_orm, AsyncSession, User, Advertisement
from sqlalchemy.exc import IntegrityError
from auth import hash_password
from aiohttp import web
import json

async def orm_context(app: web.Application) -> None:
    print("START")
    await init_orm()
    yield
    await close_orm()
    print("FINISH")

@web.middleware
async def session_middleware(request: web.Request, handler):
    async with AsyncSession() as session:
        request.session = session
        response = await handler(request)
        return response


app = web.Application()
app.cleanup_ctx.append(orm_context)  # создаем БД
app.middlewares.append(session_middleware)



def create_error(error_cls, error_message: str | dict | list):
    error = json.dumps({"error": error_message})
    return error_cls(text=error, content_type="application/json")


async def get_user_by_id(session: AsyncSession, user_id: int) -> User:
    """Получить пользователя по id."""
    user = await session.get(User, user_id)
    if user is None:
        raise create_error(web.HTTPNotFound, "Пользователь не найден")
    return user


async def add_user(session: AsyncSession, user: User) -> None:
    """Создать или обновить пользователя."""
    try:
        session.add(user)
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise create_error(web.HTTPConflict, "Пользователь уже существует")


async def get_ad_by_id(session: AsyncSession, ad_id: int) -> Advertisement:
    ad = await session.get(Advertisement, ad_id)
    if ad is None:
        raise create_error(web.HTTPNotFound, "Объявление не найдено")
    return ad


async def add_ad(session: AsyncSession, ad: Advertisement) -> None:
    try:
        session.add(ad)
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise create_error(web.HTTPConflict, "Объявление уже существует")


class UsersCollectionView(web.View):

    @property
    def session(self) -> AsyncSession:
        return self.request.session

    async def post(self):
        data = await self.request.json()
        user = User(name=data["name"], password=hash_password(data["password"]))
        await add_user(self.session, user)
        return web.json_response(user.id_json, status=201)

class UserView(web.View):

    @property
    def session(self) -> AsyncSession:
        return self.request.session

    @property
    def user_id(self) -> int:
        return int(self.request.match_info["user_id"])


    async def get_user(self) -> User:
        return await get_user_by_id(self.session, self.user_id)


    async def get(self):
        user = await self.get_user()
        return web.json_response(user.json)


    async def patch(self):
        user = await self.get_user()
        json_data = await self.request.json()
        if "name" in json_data:
            user.name = json_data["name"]
        if "password" in json_data:
            user.password = hash_password(json_data["password"])
        await add_user(self.session, user)
        return web.json_response(user.id_json)


    async def delete(self):
        user = await self.get_user()
        await self.session.delete(user)
        await self.session.commit()
        return web.json_response({"status": "Пользователь удален"})




class AdsCollectionView(web.View):
    @property
    def session(self) -> AsyncSession:
        return self.request.session

    async def post(self):
        data = await self.request.json()
        owner_id = int(data["owner_id"])
        # проверяем, что пользователь существует
        await get_user_by_id(self.session, owner_id)
        ad = Advertisement(
            title=data["title"],
            description=data["description"],
            owner_id=owner_id,
        )
        await add_ad(self.session, ad)
        return web.json_response(ad.json, status=201)


class AdItemView(web.View):
    @property
    def session(self) -> AsyncSession:
        return self.request.session

    @property
    def ad_id(self) -> int:
        return int(self.request.match_info["ad_id"])

    async def get(self):
        ad = await get_ad_by_id(self.session, self.ad_id)
        return web.json_response(ad.json)

    async def patch(self):
        ad = await get_ad_by_id(self.session, self.ad_id)
        data = await self.request.json()
        if "title" in data:
            ad.title = data["title"]
        if "description" in data:
            ad.description = data["description"]
        await add_ad(self.session, ad)
        return web.json_response(ad.json)

    async def delete(self):
        ad = await get_ad_by_id(self.session, self.ad_id)
        await self.session.delete(ad)
        await self.session.commit()
        return web.json_response({"status": "Объявление удалено"})

app.add_routes([
    web.view(r"/users", UsersCollectionView),
    web.view(r"/users/{user_id:\d+}", UserView),
    web.view(r"/ads", AdsCollectionView),
    web.view(r"/ads/{ad_id:\d+}", AdItemView),
])


web.run_app(app)
