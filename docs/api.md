# API

Префикс `/api/v1`. Списки отправляют фильтры и пагинацию в теле, поэтому это `POST`. Чтение одной записи выполняется методом `GET`, удаление методом `DELETE`, остальные команды методом `POST`.

Корзина пользователя это его заказ с пустым `placement_timestamp`. Такой заказ один. Он создаётся вместе с первой позицией. Позиция заказа называется `order_parts` и хранит товар и количество. `total_price` заказа равен сумме `price * quantity` по его позициям. Сервер пересчитывает её при каждом изменении состава. Просмотр карточки товара пишет запись в `item_views`. Отзыв ставится на позицию заказа после того, как у заказа проставлен `placement_timestamp`. В отзыве есть текст и оценка от 1 до 5. `rating` товара равен средней оценке его отзывов и лежит в том же диапазоне. Пока отзывов нет, это поле равно `null`.

Все запросы, кроме регистрации и логина, передают `Authorization: Bearer <token>`. Токен один на пользователя и действует ограниченное время с момента выдачи (по умолчанию 24 часа); после этого он перестаёт приниматься. Обновление токена тоже передаёт текущий токен: в ответ приходит новый со свежим сроком, старый перестаёт действовать. Пароль и `password_hash` в ответах не возвращаются.

Ошибки приходят в формате FastAPI.

```http
HTTP/1.1 401 Unauthorized
Content-Type: application/json

{
  "detail": "Not authenticated"
}
```

```http
HTTP/1.1 403 Forbidden
Content-Type: application/json

{
  "detail": "Admin only"
}
```

```http
HTTP/1.1 404 Not Found
Content-Type: application/json

{
  "detail": "Item not found"
}
```

```http
HTTP/1.1 422 Unprocessable Entity
Content-Type: application/json

{
  "detail": [
    {
      "loc": ["body", "quantity"],
      "msg": "Input should be greater than 0",
      "type": "greater_than"
    }
  ]
}
```

Ниже успешные ответы на одном наборе данных: пользователь `7`, категория `3`, товар `15`, заказ `4`, позиция `9`.

### Авторизация

#### `POST /api/v1/auth/register`

Регистрация покупателя. Токен не нужен. Пароль проходит ту же проверку, что и при смене пароля. Поле `is_admin` в теле не принимается: новый пользователь всегда остаётся покупателем. Занятый логин возвращает 409.

```http
POST /api/v1/auth/register HTTP/1.1
Content-Type: application/json

{
  "first_name": "Мария",
  "last_name": "Иванова",
  "login": "maria",
  "password": "Secret1!",
  "email": "maria@example.com"
}
```

```http
HTTP/1.1 201 Created
Content-Type: application/json

{
  "id": 8,
  "first_name": "Мария",
  "last_name": "Иванова",
  "email": "maria@example.com",
  "login": "maria",
  "is_admin": false
}
```

#### `POST /api/v1/auth/login`

Логин и пароль. Ответ: один токен авторизации.

```http
POST /api/v1/auth/login HTTP/1.1
Content-Type: application/json

{
  "login": "anna",
  "password": "Secret1!"
}
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{
  "token": "<token>"
}
```

#### `POST /api/v1/auth/refresh`

Текущий токен заменяется новым.

```http
POST /api/v1/auth/refresh HTTP/1.1
Authorization: Bearer <token>
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{
  "token": "<token>"
}
```

#### `POST /api/v1/auth/change-password`

Смена пароля текущего пользователя. Новый пароль не короче 8 символов и содержит строчную и заглавную латинские буквы, цифру и спецсимвол из набора ^:;,.!~`.

```http
POST /api/v1/auth/change-password HTTP/1.1
Authorization: Bearer <token>
Content-Type: application/json

{
  "current_password": "Secret1!",
  "new_password": "NewSecret1!"
}
```

```http
HTTP/1.1 204 No Content
```

### Товары

#### `POST /api/v1/items/get`

Каталог. Фильтры: имя, категория, диапазон цены, рейтинг, пагинация. Фильтр `rating` оставляет товары со средней оценкой не ниже указанной. Товары без отзывов в эту выборку не попадают.

```http
POST /api/v1/items/get HTTP/1.1
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "чай",
  "category": 3,
  "price": {
    "lower_bound": 100,
    "upper_bound": 1000
  },
  "pagination": {
    "offset": 0,
    "limit": 10
  }
}
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{
  "items": [
    {
      "id": 15,
      "name": "Чай улун",
      "price": 490.0,
      "rating": null,
      "category_id": 3
    }
  ],
  "offset": 0,
  "limit": 10
}
```

#### `GET /api/v1/items/get/{id}`

Карточка товара. Для авторизованного пользователя добавляет просмотр в `item_views`.

```http
GET /api/v1/items/get/15 HTTP/1.1
Authorization: Bearer <token>
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{
  "id": 15,
  "name": "Чай улун",
  "price": 490.0,
  "rating": null,
  "category_id": 3
}
```

#### `POST /api/v1/items/create`

Только админ. Поля: `name`, `price`, `category_id`. Рейтинг сервер ставит сам: `null`, пока у товара нет отзывов.

```http
POST /api/v1/items/create HTTP/1.1
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "Чай улун",
  "price": 490.0,
  "category_id": 3
}
```

```http
HTTP/1.1 201 Created
Content-Type: application/json

{
  "id": 15,
  "name": "Чай улун",
  "price": 490.0,
  "rating": null,
  "category_id": 3
}
```

#### `POST /api/v1/items/update/{id}`

Только админ. Любое поле можно не передавать.

```http
POST /api/v1/items/update/15 HTTP/1.1
Authorization: Bearer <token>
Content-Type: application/json

{
  "price": 520.0
}
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{
  "id": 15,
  "name": "Чай улун",
  "price": 520.0,
  "rating": null,
  "category_id": 3
}
```

#### `DELETE /api/v1/items/delete/{id}`

Только админ.

```http
DELETE /api/v1/items/delete/15 HTTP/1.1
Authorization: Bearer <token>
```

```http
HTTP/1.1 204 No Content
```

### Категории

#### `POST /api/v1/categories/get`

Список, фильтр по имени, пагинация.

```http
POST /api/v1/categories/get HTTP/1.1
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "чай",
  "pagination": {
    "offset": 0,
    "limit": 10
  }
}
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{
  "categories": [
    {
      "id": 3,
      "name": "Чай"
    }
  ],
  "offset": 0,
  "limit": 10
}
```

#### `GET /api/v1/categories/get/{id}`

```http
GET /api/v1/categories/get/3 HTTP/1.1
Authorization: Bearer <token>
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{
  "id": 3,
  "name": "Чай"
}
```

#### `POST /api/v1/categories/create`

Только админ.

```http
POST /api/v1/categories/create HTTP/1.1
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "Чай"
}
```

```http
HTTP/1.1 201 Created
Content-Type: application/json

{
  "id": 3,
  "name": "Чай"
}
```

#### `POST /api/v1/categories/update/{id}`

Только админ.

```http
POST /api/v1/categories/update/3 HTTP/1.1
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "Зелёный чай"
}
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{
  "id": 3,
  "name": "Зелёный чай"
}
```

#### `DELETE /api/v1/categories/delete/{id}`

Только админ.

```http
DELETE /api/v1/categories/delete/3 HTTP/1.1
Authorization: Bearer <token>
```

```http
HTTP/1.1 204 No Content
```

### История просмотров

#### `POST /api/v1/item-views/get`

История текущего пользователя, пагинация. Отдельного создания нет: запись появляется в `GET /api/v1/items/get/{id}`.

```http
POST /api/v1/item-views/get HTTP/1.1
Authorization: Bearer <token>
Content-Type: application/json

{
  "pagination": {
    "offset": 0,
    "limit": 10
  }
}
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{
  "item_views": [
    {
      "id": 21,
      "item_id": 15,
      "user_id": 7,
      "timestamp": "2026-12-15T17:05:00Z"
    }
  ],
  "offset": 0,
  "limit": 10
}
```

### Заказы

#### `POST /api/v1/orders/get`

Заказы текущего пользователя. `placed: false` оставляет корзину, `placed: true` оставляет оформленные заказы. Поле можно не передавать, тогда вернутся и те и другие.

```http
POST /api/v1/orders/get HTTP/1.1
Authorization: Bearer <token>
Content-Type: application/json

{
  "placed": false,
  "pagination": {
    "offset": 0,
    "limit": 10
  }
}
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{
  "orders": [
    {
      "id": 4,
      "user_id": 7,
      "placement_timestamp": null,
      "total_price": 980.0
    }
  ],
  "offset": 0,
  "limit": 10
}
```

#### `GET /api/v1/orders/get/{id}`

Заказ и его позиции.

```http
GET /api/v1/orders/get/4 HTTP/1.1
Authorization: Bearer <token>
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{
  "id": 4,
  "user_id": 7,
  "placement_timestamp": null,
  "total_price": 980.0,
  "order_parts": [
    {
      "id": 9,
      "item_id": 15,
      "order_id": 4,
      "quantity": 2
    }
  ]
}
```

#### `POST /api/v1/orders/place/{id}`

Оформление: проставляет `placement_timestamp`. Заказ должен быть корзиной текущего пользователя и содержать хотя бы одну позицию.

```http
POST /api/v1/orders/place/4 HTTP/1.1
Authorization: Bearer <token>
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{
  "id": 4,
  "user_id": 7,
  "placement_timestamp": "2026-12-15T17:40:00Z",
  "total_price": 980.0
}
```

#### `DELETE /api/v1/orders/delete/{id}`

Удаляет корзину вместе с позициями. Оформленный заказ так не удаляется.

```http
DELETE /api/v1/orders/delete/4 HTTP/1.1
Authorization: Bearer <token>
```

```http
HTTP/1.1 204 No Content
```

### Позиции заказа

#### `POST /api/v1/order-parts/create`

`item_id` и `quantity`. Позиция добавляется в корзину. Если корзины нет, она создаётся и тоже возвращается в ответе.

```http
POST /api/v1/order-parts/create HTTP/1.1
Authorization: Bearer <token>
Content-Type: application/json

{
  "item_id": 15,
  "quantity": 2
}
```

```http
HTTP/1.1 201 Created
Content-Type: application/json

{
  "order": {
    "id": 4,
    "user_id": 7,
    "placement_timestamp": null,
    "total_price": 980.0
  },
  "order_part": {
    "id": 9,
    "item_id": 15,
    "order_id": 4,
    "quantity": 2
  }
}
```

#### `POST /api/v1/order-parts/get`

Фильтр по `order_id`, пагинация.

```http
POST /api/v1/order-parts/get HTTP/1.1
Authorization: Bearer <token>
Content-Type: application/json

{
  "order_id": 4,
  "pagination": {
    "offset": 0,
    "limit": 10
  }
}
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{
  "order_parts": [
    {
      "id": 9,
      "item_id": 15,
      "order_id": 4,
      "quantity": 2
    }
  ],
  "offset": 0,
  "limit": 10
}
```

#### `GET /api/v1/order-parts/get/{id}`

```http
GET /api/v1/order-parts/get/9 HTTP/1.1
Authorization: Bearer <token>
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{
  "id": 9,
  "item_id": 15,
  "order_id": 4,
  "quantity": 2
}
```

#### `POST /api/v1/order-parts/update/{id}`

Новое `quantity`. Только пока заказ остаётся корзиной.

```http
POST /api/v1/order-parts/update/9 HTTP/1.1
Authorization: Bearer <token>
Content-Type: application/json

{
  "quantity": 3
}
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{
  "id": 9,
  "item_id": 15,
  "order_id": 4,
  "quantity": 3
}
```

#### `DELETE /api/v1/order-parts/delete/{id}`

Убрать товар из корзины.

```http
DELETE /api/v1/order-parts/delete/9 HTTP/1.1
Authorization: Bearer <token>
```

```http
HTTP/1.1 204 No Content
```

### Отзывы

#### `POST /api/v1/feedbacks/create`

`order_part_id`, текст и оценка от 1 до 5. Позиция принадлежит оформленному заказу текущего пользователя. `user_id` и `timestamp` проставляет сервер. После сохранения рейтинг товара пересчитывается: для единственной оценки 5 он становится `5.0`.

```http
POST /api/v1/feedbacks/create HTTP/1.1
Authorization: Bearer <token>
Content-Type: application/json

{
  "order_part_id": 9,
  "content": "Ароматный, заваривается быстро.",
  "rating": 5
}
```

```http
HTTP/1.1 201 Created
Content-Type: application/json

{
  "id": 3,
  "order_part_id": 9,
  "user_id": 7,
  "timestamp": "2026-12-15T18:00:00Z",
  "content": "Ароматный, заваривается быстро.",
  "rating": 5
}
```

#### `POST /api/v1/feedbacks/get`

Фильтры: `order_part_id`, `item_id`, `user_id`, пагинация. Любой фильтр можно не передавать.

```http
POST /api/v1/feedbacks/get HTTP/1.1
Authorization: Bearer <token>
Content-Type: application/json

{
  "item_id": 15,
  "pagination": {
    "offset": 0,
    "limit": 10
  }
}
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{
  "feedbacks": [
    {
      "id": 3,
      "order_part_id": 9,
      "user_id": 7,
      "timestamp": "2026-12-15T18:00:00Z",
      "content": "Ароматный, заваривается быстро.",
      "rating": 5
    }
  ],
  "offset": 0,
  "limit": 10
}
```

#### `GET /api/v1/feedbacks/get/{id}`

```http
GET /api/v1/feedbacks/get/3 HTTP/1.1
Authorization: Bearer <token>
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{
  "id": 3,
  "order_part_id": 9,
  "user_id": 7,
  "timestamp": "2026-12-15T18:00:00Z",
  "content": "Ароматный, заваривается быстро.",
  "rating": 5
}
```

#### `DELETE /api/v1/feedbacks/delete/{id}`

Пользователь удаляет свой отзыв. Если отзывов у товара не осталось, его `rating` снова становится `null`.

```http
DELETE /api/v1/feedbacks/delete/3 HTTP/1.1
Authorization: Bearer <token>
```

```http
HTTP/1.1 204 No Content
```

### Пользователи

Только админ.

#### `POST /api/v1/users/create`

`first_name`, `last_name`, `login`, пароль, `is_admin`, необязательный `email`. Пароль не короче 8 символов и содержит строчную и заглавную латинские буквы, цифру и спецсимвол из набора ^:;,.!~`. При изменении пользователя новый пароль проверяется так же.

```http
POST /api/v1/users/create HTTP/1.1
Authorization: Bearer <token>
Content-Type: application/json

{
  "first_name": "Анна",
  "last_name": "Иванова",
  "login": "anna",
  "password": "Secret1!",
  "is_admin": false,
  "email": "anna@example.com"
}
```

```http
HTTP/1.1 201 Created
Content-Type: application/json

{
  "id": 7,
  "first_name": "Анна",
  "last_name": "Иванова",
  "email": "anna@example.com",
  "login": "anna",
  "is_admin": false
}
```

#### `POST /api/v1/users/get`

Фильтры: имя, фамилия, email, login, пагинация.

```http
POST /api/v1/users/get HTTP/1.1
Authorization: Bearer <token>
Content-Type: application/json

{
  "login": "anna",
  "pagination": {
    "offset": 0,
    "limit": 10
  }
}
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{
  "users": [
    {
      "id": 7,
      "first_name": "Анна",
      "last_name": "Иванова",
      "email": "anna@example.com",
      "login": "anna",
      "is_admin": false
    }
  ],
  "offset": 0,
  "limit": 10
}
```

#### `GET /api/v1/users/get/{id}`

```http
GET /api/v1/users/get/7 HTTP/1.1
Authorization: Bearer <token>
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{
  "id": 7,
  "first_name": "Анна",
  "last_name": "Иванова",
  "email": "anna@example.com",
  "login": "anna",
  "is_admin": false
}
```

#### `POST /api/v1/users/update/{id}`

Те же поля, любое можно не передавать. Новый пароль сохраняется как хеш и в ответ не попадает.

```http
POST /api/v1/users/update/7 HTTP/1.1
Authorization: Bearer <token>
Content-Type: application/json

{
  "email": "anna.ivanova@example.com"
}
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{
  "id": 7,
  "first_name": "Анна",
  "last_name": "Иванова",
  "email": "anna.ivanova@example.com",
  "login": "anna",
  "is_admin": false
}
```

#### `DELETE /api/v1/users/delete/{id}`

```http
DELETE /api/v1/users/delete/7 HTTP/1.1
Authorization: Bearer <token>
```

```http
HTTP/1.1 204 No Content
```
