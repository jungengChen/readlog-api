def test_create_book_returns_201_and_echoes_fields(client):
    response = client.post(
        "/books",
        json={
            "title": "The Pragmatic Programmer",
            "author": "Andrew Hunt",
            "status": "reading",
            "rating": 4.5,
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["id"] == 1
    assert body["title"] == "The Pragmatic Programmer"
    assert body["author"] == "Andrew Hunt"
    assert body["status"] == "reading"
    assert body["rating"] == 4.5
    assert "created_at" in body


def test_list_books_returns_all_created_books(client):
    client.post("/books", json={"title": "Book A", "author": "Author A"})
    client.post("/books", json={"title": "Book B", "author": "Author B"})

    response = client.get("/books")

    assert response.status_code == 200
    titles = [book["title"] for book in response.json()]
    assert titles == ["Book A", "Book B"]


def test_get_book_by_id_returns_that_book(client):
    created = client.post(
        "/books", json={"title": "Target Book", "author": "Someone"}
    ).json()

    response = client.get(f"/books/{created['id']}")

    assert response.status_code == 200
    assert response.json()["title"] == "Target Book"


def test_get_missing_book_returns_404(client):
    response = client.get("/books/999")

    assert response.status_code == 404


def test_update_book_changes_only_supplied_fields(client):
    created = client.post(
        "/books",
        json={
            "title": "Old Title",
            "author": "Author",
            "status": "want",
            "rating": 3.0,
        },
    ).json()

    response = client.put(
        f"/books/{created['id']}", json={"status": "done", "rating": 5.0}
    )

    assert response.status_code == 200
    body = response.json()
    assert body["title"] == "Old Title"
    assert body["author"] == "Author"
    assert body["status"] == "done"
    assert body["rating"] == 5.0


def test_delete_book_removes_it(client):
    created = client.post("/books", json={"title": "To Delete", "author": "A"}).json()

    response = client.delete(f"/books/{created['id']}")

    assert response.status_code == 204
    assert client.get(f"/books/{created['id']}").status_code == 404


def test_create_book_with_empty_title_is_rejected(client):
    response = client.post("/books", json={"title": "", "author": "Author"})

    assert response.status_code == 422


def test_create_book_with_rating_above_5_is_rejected(client):
    response = client.post(
        "/books", json={"title": "A Book", "author": "Author", "rating": 6.0}
    )

    assert response.status_code == 422


def test_filter_books_by_status(client):
    client.post("/books", json={"title": "A", "author": "X", "status": "done"})
    client.post("/books", json={"title": "B", "author": "X", "status": "reading"})
    client.post("/books", json={"title": "C", "author": "X", "status": "done"})

    response = client.get("/books", params={"status": "done"})

    assert response.status_code == 200
    assert [book["title"] for book in response.json()] == ["A", "C"]


def test_pagination_returns_requested_slice(client):
    for title in ["A", "B", "C", "D"]:
        client.post("/books", json={"title": title, "author": "X"})

    response = client.get("/books", params={"skip": 1, "limit": 2})

    assert response.status_code == 200
    assert [book["title"] for book in response.json()] == ["B", "C"]


def test_stats_returns_counts_and_average_rating(client):
    client.post(
        "/books", json={"title": "A", "author": "X", "status": "done", "rating": 4.0}
    )
    client.post(
        "/books", json={"title": "B", "author": "X", "status": "want", "rating": 2.0}
    )
    client.post("/books", json={"title": "C", "author": "X", "status": "done"})

    response = client.get("/stats")

    assert response.status_code == 200
    assert response.json() == {
        "total": 3,
        "by_status": {"want": 1, "reading": 0, "done": 2},
        "average_rating": 3.0,
        "rated_count": 2,
    }
