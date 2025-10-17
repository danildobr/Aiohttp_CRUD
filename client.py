import asyncio
import aiohttp
async def main():
    async with aiohttp.ClientSession() as session:
        # создание пользователя
        response = await session.post(
            "http://localhost:8080/users",
            json={"name": "Данил", "password": "12345678"},
        )
        print(response.status)
        print(await response.json())

        # получить данные пользователя        
#         response = await session.get("http://localhost:8080/users/3")
#         print(response.status)
#         print(await response.json())
        
#         # обновить пользователя
        # response = await session.patch("http://localhost:8080/users/1",
        #                                json={"name": "Жора"})
        # print(response.status)
        # print(await response.json())
        
        # Удалить пользователя
        # response = await session.delete("http://localhost:8080/users/3")
        # print(response.status)
        # print(await response.json())


    # ###########################
    #     # создать объявление
        # response = await session.post("http://localhost:8080/ads",
        #         json={
        #             'title': 'куплю ноутбук',
        #             'description': 'любой',
        #             'owner_id': 2
        #             })
        # print(response.status)
        # print(await response.json())

    # Получить объявление
        # response = await session.get("http://localhost:8080/ads/3")

        # print(response.status)
        # print(await response.json())

    #     # Обновить
        # response = await session.patch("http://localhost:8080/ads/4",
        #         json={
        #             'title': 'продам ноутбук',
        #             })
        # print(response.status)
        # print(await response.json())

    #     # Удалить

        # response = await session.delete("http://localhost:8080/ads/1")
        # print(response.status)
        # print(await response.json())

asyncio.run(main())
