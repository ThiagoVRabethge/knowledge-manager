def test_user_theme_defaults_are_returned(client, auth_headers):
    response = client.get("/auth/me", headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["theme"]["font_family"] == "system"
    assert response.json()["theme"]["accent_color"] == "#8b5cf6"


def test_user_theme_is_saved_and_returned(client, auth_headers):
    theme = {
        "name": "Leitura",
        "font_family": "serif",
        "accent_color": "#ff8800",
        "background_color": "#121212",
        "surface_color": "#202020",
        "text_color": "#eeeeee",
    }

    response = client.patch("/auth/theme", headers=auth_headers, json=theme)

    assert response.status_code == 200
    assert response.json()["theme"] == theme
    assert client.get("/auth/me", headers=auth_headers).json()["theme"] == theme


def test_user_theme_rejects_unsafe_colors_and_fonts(client, auth_headers):
    unsafe_color = client.patch(
        "/auth/theme",
        headers=auth_headers,
        json={"accent_color": "red; background:url(javascript:alert(1))"},
    )
    unsupported_font = client.patch(
        "/auth/theme",
        headers=auth_headers,
        json={"font_family": "url(https://example.com/font.css)"},
    )

    assert unsafe_color.status_code == 422
    assert unsupported_font.status_code == 422
