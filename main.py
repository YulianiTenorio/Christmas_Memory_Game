import flet as ft
import random
import asyncio
import time

# ============================================================
# CHRISTMAS MEMORY
# Juego de memoria navideño con dos niveles:
# 8 tarjetas (4x2) y 16 tarjetas (4x4).
# Las tarjetas siempre conservan proporción 1:1.
# ============================================================

SYMBOLS = ["🎅", "🎄", "🎁", "⛄", "🦌", "🔔", "⭐", "🍪"]

SKY = "#8FD0F4"
ICE = "#EAF6FD"
SNOW = "#FFFFFF"
RED = "#C91625"
RED_DARK = "#8F101B"
GREEN = "#16843D"
GREEN_DARK = "#07552D"
GOLD = "#FFC247"
CREAM = "#FFF2D7"
BROWN = "#54251D"
BLUE = "#18A9E8"


def main(page: ft.Page):
    page.title = "Christmas Memory 🎄"
    page.bgcolor = ICE
    page.padding = 0
    page.theme_mode = ft.ThemeMode.LIGHT
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.scroll = ft.ScrollMode.AUTO
    page.window_min_width = 1000
    page.window_min_height = 650
    page.window_maximized = True

    # ---------------- Estado del juego ----------------
    current_screen = "menu"
    cards = []
    revealed = []
    matched = set()
    moves = 0
    pairs = 0
    total_pairs = 4
    total_cards = 8
    start_time = None
    finished = False
    locked = False
    previewing = False
    elapsed_final = 0

    moves_text = ft.Text("Movimientos: 0", size=18, color=BROWN,
                         weight=ft.FontWeight.BOLD)
    pairs_text = ft.Text("Parejas: 0 / 4", size=18, color=RED,
                         weight=ft.FontWeight.BOLD)
    timer_text = ft.Text("Tiempo: 00:00", size=18, color=BROWN,
                         weight=ft.FontWeight.BOLD)
    message_text = ft.Text(
        "¡Encuentra todas las parejas navideñas!",
        size=18, color=GREEN_DARK, weight=ft.FontWeight.BOLD,
        text_align=ft.TextAlign.CENTER
    )
    board = ft.Column(spacing=10,
                      horizontal_alignment=ft.CrossAxisAlignment.CENTER)

    # ---------------- Elementos visuales reutilizables ----------------
    def action_button(label, handler, color=RED, width=230, height=54):
        """Botón navideño grande, redondeado y con borde dorado."""
        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.Text(label, size=17, color=SNOW,
                            weight=ft.FontWeight.BOLD,
                            text_align=ft.TextAlign.CENTER),
                ],
                alignment=ft.MainAxisAlignment.CENTER,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            width=width,
            height=height,
            bgcolor=color,
            border=ft.Border.all(3, GOLD),
            border_radius=30,
            alignment=ft.Alignment.CENTER,
            padding=10,
            on_click=handler,
            shadow=ft.BoxShadow(
                spread_radius=1, blur_radius=7, color="#66000000",
                offset=ft.Offset(0, 4)
            ),
        )

    def cream_button(label, handler, width=230):
        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.Text(label, size=18, color=BROWN,
                            weight=ft.FontWeight.BOLD,
                            text_align=ft.TextAlign.CENTER),
                ],
                alignment=ft.MainAxisAlignment.CENTER,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            width=width,
            height=58,
            bgcolor=CREAM,
            border=ft.Border.all(4, GOLD),
            border_radius=32,
            alignment=ft.Alignment.CENTER,
            padding=10,
            on_click=handler,
            shadow=ft.BoxShadow(
                spread_radius=1, blur_radius=6, color="#55000000",
                offset=ft.Offset(0, 4)
            ),
        )

    def garland():
        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.Text("🔴  🟡  🟢  🔵  🟡  🔴  🟢  🟡  🔵  🔴",
                            size=21, text_align=ft.TextAlign.CENTER)
                ],
                alignment=ft.MainAxisAlignment.CENTER,
            ),
            bgcolor=RED_DARK,
            border_radius=18,
            padding=8,
            width=650,
        )

    def title_sign():
        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.Text("🎄", size=35),
                    ft.Text("CHRISTMAS", size=34, color=RED,
                            weight=ft.FontWeight.W_900),
                    ft.Text("MEMORY", size=34, color=GREEN_DARK,
                            weight=ft.FontWeight.W_900),
                    ft.Text("🎄", size=35),
                ],
                alignment=ft.MainAxisAlignment.CENTER,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                wrap=True,
                spacing=5,
            ),
            bgcolor=CREAM,
            border=ft.Border.all(5, RED),
            border_radius=25,
            padding=12,
            width=760,
            shadow=ft.BoxShadow(
                spread_radius=1, blur_radius=8, color="#6B000000",
                offset=ft.Offset(0, 4)
            ),
        )

    def footer():
        return ft.Text("✨  Made with Christmas spirit  ✨",
                       size=14, color=RED_DARK,
                       text_align=ft.TextAlign.CENTER)

    def candy_panel(content, width=850):
        return ft.Container(
            content=content,
            width=width,
            bgcolor=CREAM,
            border=ft.Border.all(7, RED),
            border_radius=32,
            padding=20,
            shadow=ft.BoxShadow(
                spread_radius=1, blur_radius=8, color="#55000000",
                offset=ft.Offset(0, 4)
            ),
        )

    def screen_shell(content, spacing=14):
        """Pantallas secundarias sobre el mismo paisaje navideño, sin recortar."""
        page.clean()
        screen_w = page.width or 1200
        screen_h = page.height or 675
        page.add(
            ft.Stack(
                expand=True,
                controls=[
                    ft.Image(
                        src="assets/christmas_background.png",
                        width=screen_w,
                        height=screen_h,
                        fit=ft.BoxFit.CONTAIN,
                    ),
                    ft.Container(
                        content=ft.Column(
                            controls=[content, footer()],
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            alignment=ft.MainAxisAlignment.CENTER,
                            spacing=spacing,
                            scroll=ft.ScrollMode.AUTO,
                        ),
                        alignment=ft.Alignment.CENTER,
                        expand=True,
                        padding=18,
                    ),
                ],
            )
        )
        page.update()

    # ---------------- Menú principal ----------------
    def show_menu(e=None):
        nonlocal current_screen
        current_screen = "menu"
        page.clean()

        # Diseño final enviado: imagen 1672 x 941 (relación 16:9 aprox.).
        # Se calcula el tamaño disponible y se usa CONTAIN para no cortar nada.
        screen_w = page.width or 1200
        screen_h = page.height or 675
        aspect = 1672 / 941
        display_w = min(screen_w, screen_h * aspect)
        display_h = display_w / aspect
        scale_x = display_w / 1672
        scale_y = display_h / 941

        menu_stack = ft.Stack(
            width=display_w,
            height=display_h,
            controls=[
                ft.Image(
                    src="assets/christmas_menu.png",
                    width=display_w,
                    height=display_h,
                    fit=ft.BoxFit.CONTAIN,
                ),
                # Botones transparentes alineados con la ilustración final.
                ft.Container(
                    left=408 * scale_x, top=274 * scale_y,
                    width=400 * scale_x, height=91 * scale_y,
                    bgcolor="#00000000", on_click=show_instructions,
                ),
                ft.Container(
                    left=852 * scale_x, top=274 * scale_y,
                    width=390 * scale_x, height=91 * scale_y,
                    bgcolor="#00000000", on_click=show_settings,
                ),
                ft.Container(
                    left=418 * scale_x, top=709 * scale_y,
                    width=370 * scale_x, height=118 * scale_y,
                    bgcolor="#00000000",
                    on_click=lambda e: start_game(8),
                ),
                ft.Container(
                    left=857 * scale_x, top=709 * scale_y,
                    width=375 * scale_x, height=118 * scale_y,
                    bgcolor="#00000000",
                    on_click=lambda e: start_game(16),
                ),
            ],
        )

        page.add(
            ft.Container(
                content=menu_stack,
                alignment=ft.Alignment.CENTER,
                expand=True,
            )
        )
        page.update()

    # ---------------- Instrucciones y configuración ----------------
    def show_instructions(e=None):
        nonlocal current_screen
        current_screen = "instructions"
        page.clean()

        # Ilustración independiente de instrucciones. Se conserva su proporción
        # y se añade una zona clicable sobre el botón Back to Menu dibujado.
        screen_w = page.width or 1200
        screen_h = page.height or 675
        source_w, source_h = 1117, 460
        # Ajuste CONTAIN real: deja márgenes de seguridad para que la
        # ilustración completa se vea incluso con barras y ventanas distintas.
        display_w = min(screen_w - 36, (screen_h - 72) * source_w / source_h)
        display_h = display_w * source_h / source_w
        sx, sy = display_w / source_w, display_h / source_h
        art = ft.Stack(
            width=display_w,
            height=display_h,
            controls=[
                ft.Image(
                    src="assets/christmas_instructions.png",
                    width=display_w,
                    height=display_h,
                    fit=ft.BoxFit.CONTAIN,
                ),
                ft.Container(
                    left=425 * sx, top=398 * sy,
                    width=270 * sx, height=60 * sy,
                    bgcolor="#00000000",
                    on_click=show_menu,
                ),
            ],
        )
        page.add(ft.Container(content=art, alignment=ft.Alignment.CENTER, expand=True))
        page.update()

    def show_settings(e=None):
        nonlocal current_screen
        current_screen = "settings"
        settings_panel = candy_panel(
            ft.Column(
                controls=[
                    ft.Text("⚙️  Settings", size=29, color=RED_DARK,
                            weight=ft.FontWeight.BOLD),
                    ft.Text("Choose a game mode from the main menu:",
                            size=19, color=BROWN),
                    ft.Row(
                        controls=[
                            ft.Text("🎅  Easy: 8 cards", size=19,
                                    color=GREEN_DARK,
                                    weight=ft.FontWeight.BOLD),
                            ft.Text("🎄  Classic: 16 cards", size=19,
                                    color=RED_DARK,
                                    weight=ft.FontWeight.BOLD),
                        ],
                        alignment=ft.MainAxisAlignment.CENTER,
                        wrap=True,
                        spacing=25,
                    ),
                    ft.Text("All cards are square and the board adapts to the level.",
                            size=17, color=BROWN,
                            text_align=ft.TextAlign.CENTER),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=18,
            ),
            650,
        )
        screen_shell(
            ft.Column(
                controls=[
                    title_sign(),
                    settings_panel,
                    action_button("⬅  Back to Menu", show_menu, RED, 260),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=20,
            )
        )

    # ---------------- Tablero y lógica ----------------
    def update_card(index):
        data = cards[index]
        control = data["control"]
        symbol = data["symbol"]

        if index in matched:
            control.content = ft.Text(symbol, size=36)
            control.bgcolor = "#DDF3DF"
            control.border = ft.Border.all(4, GREEN)
        elif index in revealed or previewing:
            control.content = ft.Text(symbol, size=36)
            control.bgcolor = CREAM
            control.border = ft.Border.all(4, GOLD)
        else:
            control.content = ft.Text("❄️", size=36, color=BLUE)
            control.bgcolor = RED
            control.border = ft.Border.all(4, GOLD)

    def update_stats():
        moves_text.value = f"Moves: {moves}"
        pairs_text.value = f"Pairs: {pairs} / {total_pairs}"

    def build_board():
        board.controls.clear()
        cards.clear()
        revealed.clear()
        matched.clear()

        symbols = SYMBOLS[:total_pairs] * 2
        random.shuffle(symbols)

        # Cuadrados perfectos: 4x2 o 4x4.
        card_size = 124 if total_cards == 8 else 102
        columns = 4
        rows = total_cards // columns

        for row in range(rows):
            row_cards = []
            for col in range(columns):
                index = row * columns + col
                card = ft.Container(
                    content=ft.Text("❄️", size=36, color=BLUE),
                    width=card_size,
                    height=card_size,
                    bgcolor=RED,
                    border=ft.Border.all(4, GOLD),
                    border_radius=17,
                    alignment=ft.Alignment.CENTER,
                    on_click=lambda e, i=index: flip_card(i),
                    animate=ft.Animation(180, "easeInOut"),
                    shadow=ft.BoxShadow(
                        spread_radius=1, blur_radius=5,
                        color="#44000000", offset=ft.Offset(0, 3)
                    ),
                )
                cards.append({"control": card, "symbol": symbols[index]})
                row_cards.append(card)

            board.controls.append(
                ft.Row(
                    controls=row_cards,
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=11,
                )
            )

    def render_game():
        page.clean()
        screen_w = page.width or 1200
        screen_h = page.height or 675
        game_content = ft.Column(
            controls=[
                title_sign(),
                ft.Text("Find all the Christmas pairs!",
                        size=19, color=BROWN, weight=ft.FontWeight.BOLD),
                ft.Container(
                    content=ft.Row(
                        controls=[moves_text, pairs_text],
                        alignment=ft.MainAxisAlignment.SPACE_EVENLY,
                        wrap=True,
                    ),
                    bgcolor="#FFF2D7",
                    border=ft.Border.all(3, GREEN),
                    border_radius=24,
                    padding=12,
                    width=590,
                ),
                timer_text,
                board,
                message_text,
                ft.Row(
                    controls=[
                        action_button("🏠  MENU", show_menu, "#80552C", 180),
                        action_button("🔄  RESTART", restart_game, RED, 190),
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=14,
                    wrap=True,
                ),
                footer(),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=9,
            scroll=ft.ScrollMode.AUTO,
        )
        page.add(
            ft.Stack(
                expand=True,
                controls=[
                    ft.Image(
                        src="assets/christmas_background.png",
                        width=screen_w,
                        height=screen_h,
                        fit=ft.BoxFit.CONTAIN,
                    ),
                    ft.Container(
                        content=game_content,
                        alignment=ft.Alignment.CENTER,
                        expand=True,
                        padding=10,
                    ),
                ],
            )
        )
        page.update()

    def start_game(number_of_cards):
        nonlocal current_screen, total_cards, total_pairs
        nonlocal moves, pairs, start_time, finished, locked, previewing, elapsed_final

        current_screen = "game"
        total_cards = number_of_cards
        total_pairs = number_of_cards // 2
        moves = 0
        pairs = 0
        finished = False
        locked = True
        previewing = True
        elapsed_final = 0
        # El cronómetro empieza después de la vista previa, cuando ya se puede jugar.
        start_time = None

        moves_text.value = "Moves: 0"
        pairs_text.value = f"Pairs: 0 / {total_pairs}"
        timer_text.value = "Time: 00:00"
        message_text.value = "Find all the Christmas pairs!"
        build_board()
        # Mostrar todas las cartas descubiertas al iniciar, durante 2 segundos.
        revealed.extend(range(total_cards))
        render_game()

        async def preview_cards():
            nonlocal previewing, locked, start_time
            await asyncio.sleep(2)
            if current_screen != "game" or finished:
                return
            previewing = False
            revealed.clear()
            for card_index in range(total_cards):
                update_card(card_index)
            message_text.value = "Find all the Christmas pairs!"
            start_time = time.time()
            locked = False
            page.update()

        page.run_task(preview_cards)

    def restart_game(e=None):
        start_game(total_cards)

    def show_victory():
        nonlocal current_screen
        current_screen = "victory"
        page.clean()

        # Ilustración independiente de victoria. Los valores de ejemplo de la
        # imagen se cubren y se sustituyen por las estadísticas reales del juego.
        screen_w = page.width or 1200
        screen_h = page.height or 675
        source_w, source_h = 1117, 464
        display_w = min(screen_w - 36, (screen_h - 72) * source_w / source_h)
        display_h = display_w * source_h / source_w
        sx, sy = display_w / source_w, display_h / source_h

        live_stats = ft.Container(
            left=380 * sx, top=270 * sy,
            width=355 * sx, height=105 * sy,
            bgcolor="#FFF4DF",
            border_radius=18,
            alignment=ft.Alignment.CENTER,
            content=ft.Column(
                controls=[
                    ft.Text(
                        f"⏱  Time: {elapsed_final // 60:02d}:{elapsed_final % 60:02d}",
                        size=max(13, 19 * sx), color=BROWN,
                        weight=ft.FontWeight.BOLD,
                    ),
                    ft.Text(
                        f"↔  Moves: {moves}",
                        size=max(13, 19 * sx), color=BROWN,
                        weight=ft.FontWeight.BOLD,
                    ),
                    ft.Text(
                        f"✓  Pairs found: {pairs} / {total_pairs}",
                        size=max(13, 19 * sx), color=GREEN_DARK,
                        weight=ft.FontWeight.BOLD,
                    ),
                ],
                spacing=3,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                alignment=ft.MainAxisAlignment.CENTER,
            ),
        )

        art = ft.Stack(
            width=display_w,
            height=display_h,
            controls=[
                ft.Image(
                    src="assets/christmas_victory.png",
                    width=display_w,
                    height=display_h,
                    fit=ft.BoxFit.CONTAIN,
                ),
                live_stats,
                # Zonas transparentes sobre los botones ilustrados.
                ft.Container(
                    left=275 * sx, top=398 * sy,
                    width=275 * sx, height=62 * sy,
                    bgcolor="#00000000",
                    on_click=show_menu,
                ),
                ft.Container(
                    left=575 * sx, top=398 * sy,
                    width=275 * sx, height=62 * sy,
                    bgcolor="#00000000",
                    on_click=lambda e: start_game(total_cards),
                ),
            ],
        )
        page.add(ft.Container(content=art, alignment=ft.Alignment.CENTER, expand=True))
        page.update()

    def flip_card(index):
        nonlocal moves, pairs, finished, locked, elapsed_final

        if current_screen != "game" or finished or locked:
            return
        if index in revealed or index in matched or len(revealed) >= 2:
            return

        revealed.append(index)
        update_card(index)

        if len(revealed) == 2:
            moves += 1
            update_stats()
            first, second = revealed

            if cards[first]["symbol"] == cards[second]["symbol"]:
                matched.add(first)
                matched.add(second)
                pairs += 1
                revealed.clear()
                update_stats()
                update_card(first)
                update_card(second)
                message_text.value = "Great match! 🎉"

                if pairs == total_pairs:
                    finished = True
                    elapsed_final = int(time.time() - start_time)
                    show_victory()
                    return
            else:
                locked = True
                message_text.value = "No match! The cards will turn over 🎁"
                page.update()

                async def hide_cards():
                    nonlocal locked
                    await asyncio.sleep(1.1)

                    if current_screen == "game" and len(revealed) == 2:
                        cards_to_hide = list(revealed)
                        revealed.clear()
                        for card_index in cards_to_hide:
                            update_card(card_index)
                        message_text.value = "Keep looking for the pairs!"
                    locked = False
                    page.update()

                page.run_task(hide_cards)

        page.update()

    async def clock():
        while True:
            await asyncio.sleep(1)
            if current_screen == "game" and start_time is not None and not finished:
                elapsed = int(time.time() - start_time)
                timer_text.value = (
                    f"Time: {elapsed // 60:02d}:{elapsed % 60:02d}"
                )
                page.update()

    show_menu()
    page.run_task(clock)


ft.run(main, assets_dir="assets")