"""13 jezykow. Klucze identyczne w grze i w HMSetting."""
LANGS = [
    ("pl", "Polski"), ("en", "English"), ("de", "Deutsch"), ("fr", "Français"),
    ("es", "Español"), ("it", "Italiano"), ("pt", "Português"), ("zh", "中文"),
    ("uk", "Українська"), ("ru", "Русский"), ("cs", "Čeština"), ("nl", "Nederlands"),
    ("tr", "Türkçe"),
]
CODES = [c for c, _ in LANGS]

KEYS = ["play", "levels", "shop", "settings", "quit", "back", "select_level", "level", "coins",
        "deaths", "lives", "paused", "resume", "restart", "main_menu", "level_done", "next",
        "secret", "checkpoint", "buy", "owned", "selected", "choose", "no_coins", "extra_life",
        "extra_life_desc", "characters", "hint_play", "locked", "yes", "no", "confirm_menu",
        "world", "set_title", "language", "resolution", "fullscreen", "sound", "volume", "on",
        "off", "save", "saved", "reset", "reset_task", "answer", "wrong", "reset_wait",
        "cancel", "reset_done", "repair", "setup_missing", "confirm_quit", "continue"]

_T = {}
def _add(code, *vals):
    assert len(vals) == len(KEYS), (code, len(vals), len(KEYS))
    _T[code] = dict(zip(KEYS, vals))

_add("pl", "GRAJ", "POZIOMY", "SKLEP", "USTAWIENIA", "WYJŚCIE", "WRÓĆ", "WYBIERZ POZIOM", "Poziom", "Monety",
 "Śmierci", "Życia", "PAUZA", "WRÓĆ DO GRY", "ZACZNIJ OD NOWA", "MENU GŁÓWNE", "POZIOM UKOŃCZONY", "DALEJ",
 "SEKRET ODNALEZIONY! +10", "Punkt kontrolny", "KUP", "Kupiona", "WYBRANA", "WYBIERZ", "Za mało monet", "Dodatkowe życie",
 "Chroni przed jedną śmiercią", "POSTACIE", "← → ruch    SPACJA skok    ESC pauza", "Zablokowany", "TAK", "NIE",
 "Wyjść do menu głównego? Postęp poziomu zostanie utracony.", "Świat", "USTAWIENIA HOP MUSHROOM", "Język", "Rozdzielczość",
 "Pełny ekran", "Dźwięk", "Głośność", "Włączony", "Wyłączony", "ZAPISZ", "Ustawienia zapisane.", "RESETUJ PAMIĘĆ",
 "Rozwiąż zadanie, aby zresetować pamięć:", "Wynik", "Zły wynik!", "Reset za {n} s", "ANULUJ", "Pamięć gry została zresetowana.",
 "Odinstaluj lub napraw grę", "Nie znaleziono pliku setup.exe w folderze gry.", "Wyjść z gry?", "KONTYNUUJ")
_add("en", "PLAY", "LEVELS", "SHOP", "SETTINGS", "QUIT", "BACK", "SELECT LEVEL", "Level", "Coins",
 "Deaths", "Lives", "PAUSED", "RESUME", "RESTART", "MAIN MENU", "LEVEL COMPLETE", "NEXT",
 "SECRET FOUND! +10", "Checkpoint", "BUY", "Owned", "SELECTED", "SELECT", "Not enough coins", "Extra life",
 "Protects from one death", "CHARACTERS", "← → move    SPACE jump    ESC pause", "Locked", "YES", "NO",
 "Quit to main menu? Level progress will be lost.", "World", "HOP MUSHROOM SETTINGS", "Language", "Resolution",
 "Fullscreen", "Sound", "Volume", "On", "Off", "SAVE", "Settings saved.", "RESET MEMORY",
 "Solve the task to reset memory:", "Answer", "Wrong answer!", "Reset in {n} s", "CANCEL", "Game memory has been reset.",
 "Uninstall or repair the game", "setup.exe was not found in the game folder.", "Quit the game?", "CONTINUE")
_add("de", "SPIELEN", "LEVEL", "SHOP", "EINSTELLUNGEN", "BEENDEN", "ZURÜCK", "LEVEL WÄHLEN", "Level", "Münzen",
 "Tode", "Leben", "PAUSE", "WEITER", "NEUSTART", "HAUPTMENÜ", "LEVEL GESCHAFFT", "WEITER",
 "GEHEIMNIS GEFUNDEN! +10", "Kontrollpunkt", "KAUFEN", "Gekauft", "GEWÄHLT", "WÄHLEN", "Zu wenig Münzen", "Extraleben",
 "Schützt vor einem Tod", "FIGUREN", "← → laufen    LEERTASTE springen    ESC Pause", "Gesperrt", "JA", "NEIN",
 "Zum Hauptmenü? Der Levelfortschritt geht verloren.", "Welt", "HOP MUSHROOM EINSTELLUNGEN", "Sprache", "Auflösung",
 "Vollbild", "Ton", "Lautstärke", "An", "Aus", "SPEICHERN", "Einstellungen gespeichert.", "SPEICHER ZURÜCKSETZEN",
 "Löse die Aufgabe, um den Speicher zurückzusetzen:", "Ergebnis", "Falsch!", "Reset in {n} s", "ABBRECHEN", "Spielspeicher wurde zurückgesetzt.",
 "Spiel deinstallieren oder reparieren", "setup.exe wurde im Spielordner nicht gefunden.", "Spiel beenden?", "FORTSETZEN")
_add("fr", "JOUER", "NIVEAUX", "BOUTIQUE", "PARAMÈTRES", "QUITTER", "RETOUR", "CHOISIR UN NIVEAU", "Niveau", "Pièces",
 "Morts", "Vies", "PAUSE", "REPRENDRE", "RECOMMENCER", "MENU PRINCIPAL", "NIVEAU TERMINÉ", "SUIVANT",
 "SECRET TROUVÉ ! +10", "Point de contrôle", "ACHETER", "Acheté", "CHOISI", "CHOISIR", "Pas assez de pièces", "Vie supplémentaire",
 "Protège d'une mort", "PERSONNAGES", "← → déplacer    ESPACE saut    ÉCHAP pause", "Verrouillé", "OUI", "NON",
 "Retour au menu ? La progression du niveau sera perdue.", "Monde", "PARAMÈTRES DE HOP MUSHROOM", "Langue", "Résolution",
 "Plein écran", "Son", "Volume", "Activé", "Désactivé", "ENREGISTRER", "Paramètres enregistrés.", "RÉINITIALISER LA MÉMOIRE",
 "Résolvez le calcul pour réinitialiser la mémoire :", "Résultat", "Mauvaise réponse !", "Réinitialisation dans {n} s", "ANNULER", "La mémoire du jeu a été réinitialisée.",
 "Désinstaller ou réparer le jeu", "setup.exe est introuvable dans le dossier du jeu.", "Quitter le jeu ?", "CONTINUER")
_add("es", "JUGAR", "NIVELES", "TIENDA", "AJUSTES", "SALIR", "VOLVER", "ELEGIR NIVEL", "Nivel", "Monedas",
 "Muertes", "Vidas", "PAUSA", "CONTINUAR", "REINICIAR", "MENÚ PRINCIPAL", "NIVEL COMPLETADO", "SIGUIENTE",
 "¡SECRETO ENCONTRADO! +10", "Punto de control", "COMPRAR", "Comprado", "ELEGIDO", "ELEGIR", "Monedas insuficientes", "Vida extra",
 "Protege de una muerte", "PERSONAJES", "← → mover    ESPACIO saltar    ESC pausa", "Bloqueado", "SÍ", "NO",
 "¿Volver al menú? Se perderá el progreso del nivel.", "Mundo", "AJUSTES DE HOP MUSHROOM", "Idioma", "Resolución",
 "Pantalla completa", "Sonido", "Volumen", "Activado", "Desactivado", "GUARDAR", "Ajustes guardados.", "REINICIAR MEMORIA",
 "Resuelve la operación para reiniciar la memoria:", "Resultado", "¡Respuesta incorrecta!", "Reinicio en {n} s", "CANCELAR", "La memoria del juego se ha reiniciado.",
 "Desinstalar o reparar el juego", "No se encontró setup.exe en la carpeta del juego.", "¿Salir del juego?", "CONTINUAR")
_add("it", "GIOCA", "LIVELLI", "NEGOZIO", "IMPOSTAZIONI", "ESCI", "INDIETRO", "SCEGLI LIVELLO", "Livello", "Monete",
 "Morti", "Vite", "PAUSA", "RIPRENDI", "RICOMINCIA", "MENU PRINCIPALE", "LIVELLO COMPLETATO", "AVANTI",
 "SEGRETO TROVATO! +10", "Checkpoint", "COMPRA", "Acquistato", "SCELTO", "SCEGLI", "Monete insufficienti", "Vita extra",
 "Protegge da una morte", "PERSONAGGI", "← → muovi    SPAZIO salta    ESC pausa", "Bloccato", "SÌ", "NO",
 "Tornare al menu? I progressi del livello andranno persi.", "Mondo", "IMPOSTAZIONI DI HOP MUSHROOM", "Lingua", "Risoluzione",
 "Schermo intero", "Audio", "Volume", "Attivo", "Disattivo", "SALVA", "Impostazioni salvate.", "AZZERA MEMORIA",
 "Risolvi il calcolo per azzerare la memoria:", "Risultato", "Risposta errata!", "Azzeramento tra {n} s", "ANNULLA", "La memoria del gioco è stata azzerata.",
 "Disinstalla o ripara il gioco", "setup.exe non trovato nella cartella del gioco.", "Uscire dal gioco?", "CONTINUA")
_add("pt", "JOGAR", "NÍVEIS", "LOJA", "CONFIGURAÇÕES", "SAIR", "VOLTAR", "ESCOLHER NÍVEL", "Nível", "Moedas",
 "Mortes", "Vidas", "PAUSA", "CONTINUAR", "REINICIAR", "MENU PRINCIPAL", "NÍVEL CONCLUÍDO", "PRÓXIMO",
 "SEGREDO ENCONTRADO! +10", "Ponto de controle", "COMPRAR", "Comprado", "ESCOLHIDO", "ESCOLHER", "Moedas insuficientes", "Vida extra",
 "Protege de uma morte", "PERSONAGENS", "← → mover    ESPAÇO pular    ESC pausa", "Bloqueado", "SIM", "NÃO",
 "Voltar ao menu? O progresso do nível será perdido.", "Mundo", "CONFIGURAÇÕES DO HOP MUSHROOM", "Idioma", "Resolução",
 "Tela cheia", "Som", "Volume", "Ligado", "Desligado", "SALVAR", "Configurações salvas.", "REDEFINIR MEMÓRIA",
 "Resolva a conta para redefinir a memória:", "Resultado", "Resposta errada!", "Redefinição em {n} s", "CANCELAR", "A memória do jogo foi redefinida.",
 "Desinstalar ou reparar o jogo", "setup.exe não foi encontrado na pasta do jogo.", "Sair do jogo?", "CONTINUAR")
_add("zh", "开始游戏", "关卡", "商店", "设置", "退出", "返回", "选择关卡", "关卡", "金币",
 "死亡", "生命", "暂停", "继续游戏", "重新开始", "主菜单", "关卡完成", "下一关",
 "发现秘密！+10", "检查点", "购买", "已拥有", "已选择", "选择", "金币不足", "额外生命",
 "抵挡一次死亡", "角色", "← → 移动    空格 跳跃    ESC 暂停", "未解锁", "是", "否",
 "返回主菜单？本关进度将丢失。", "世界", "HOP MUSHROOM 设置", "语言", "分辨率",
 "全屏", "声音", "音量", "开", "关", "保存", "设置已保存。", "重置存档",
 "解答算式以重置存档：", "答案", "答案错误！", "{n} 秒后重置", "取消", "游戏存档已重置。",
 "卸载或修复游戏", "在游戏文件夹中找不到 setup.exe。", "退出游戏？", "继续")
_add("uk", "ГРАТИ", "РІВНІ", "МАГАЗИН", "НАЛАШТУВАННЯ", "ВИХІД", "НАЗАД", "ОБЕРИ РІВЕНЬ", "Рівень", "Монети",
 "Смерті", "Життя", "ПАУЗА", "ПРОДОВЖИТИ", "ПОЧАТИ СПОЧАТКУ", "ГОЛОВНЕ МЕНЮ", "РІВЕНЬ ПРОЙДЕНО", "ДАЛІ",
 "СЕКРЕТ ЗНАЙДЕНО! +10", "Контрольна точка", "КУПИТИ", "Куплено", "ОБРАНО", "ОБРАТИ", "Замало монет", "Додаткове життя",
 "Захищає від однієї смерті", "ПЕРСОНАЖІ", "← → рух    ПРОБІЛ стрибок    ESC пауза", "Заблоковано", "ТАК", "НІ",
 "Вийти в головне меню? Прогрес рівня буде втрачено.", "Світ", "НАЛАШТУВАННЯ HOP MUSHROOM", "Мова", "Роздільна здатність",
 "Повний екран", "Звук", "Гучність", "Увімк.", "Вимк.", "ЗБЕРЕГТИ", "Налаштування збережено.", "СКИНУТИ ПАМ'ЯТЬ",
 "Розв'яжіть приклад, щоб скинути пам'ять:", "Відповідь", "Неправильно!", "Скидання через {n} с", "СКАСУВАТИ", "Пам'ять гри скинуто.",
 "Видалити або відновити гру", "Файл setup.exe не знайдено в папці гри.", "Вийти з гри?", "ПРОДОВЖИТИ")
_add("ru", "ИГРАТЬ", "УРОВНИ", "МАГАЗИН", "НАСТРОЙКИ", "ВЫХОД", "НАЗАД", "ВЫБЕРИ УРОВЕНЬ", "Уровень", "Монеты",
 "Смерти", "Жизни", "ПАУЗА", "ПРОДОЛЖИТЬ", "НАЧАТЬ СНАЧАЛА", "ГЛАВНОЕ МЕНЮ", "УРОВЕНЬ ПРОЙДЕН", "ДАЛЕЕ",
 "СЕКРЕТ НАЙДЕН! +10", "Контрольная точка", "КУПИТЬ", "Куплено", "ВЫБРАНО", "ВЫБРАТЬ", "Недостаточно монет", "Дополнительная жизнь",
 "Защищает от одной смерти", "ПЕРСОНАЖИ", "← → движение    ПРОБЕЛ прыжок    ESC пауза", "Закрыто", "ДА", "НЕТ",
 "Выйти в главное меню? Прогресс уровня будет потерян.", "Мир", "НАСТРОЙКИ HOP MUSHROOM", "Язык", "Разрешение",
 "Полный экран", "Звук", "Громкость", "Вкл.", "Выкл.", "СОХРАНИТЬ", "Настройки сохранены.", "СБРОСИТЬ ПАМЯТЬ",
 "Решите пример, чтобы сбросить память:", "Ответ", "Неверно!", "Сброс через {n} с", "ОТМЕНА", "Память игры сброшена.",
 "Удалить или восстановить игру", "Файл setup.exe не найден в папке игры.", "Выйти из игры?", "ПРОДОЛЖИТЬ")
_add("cs", "HRÁT", "ÚROVNĚ", "OBCHOD", "NASTAVENÍ", "KONEC", "ZPĚT", "VYBER ÚROVEŇ", "Úroveň", "Mince",
 "Smrti", "Životy", "PAUZA", "POKRAČOVAT", "ZAČÍT ZNOVU", "HLAVNÍ MENU", "ÚROVEŇ DOKONČENA", "DALŠÍ",
 "TAJEMSTVÍ NALEZENO! +10", "Kontrolní bod", "KOUPIT", "Koupeno", "VYBRÁNO", "VYBRAT", "Nedostatek mincí", "Extra život",
 "Chrání před jednou smrtí", "POSTAVY", "← → pohyb    MEZERNÍK skok    ESC pauza", "Zamčeno", "ANO", "NE",
 "Zpět do menu? Postup v úrovni bude ztracen.", "Svět", "NASTAVENÍ HOP MUSHROOM", "Jazyk", "Rozlišení",
 "Celá obrazovka", "Zvuk", "Hlasitost", "Zapnuto", "Vypnuto", "ULOŽIT", "Nastavení uloženo.", "RESETOVAT PAMĚŤ",
 "Vyřeš příklad pro reset paměti:", "Výsledek", "Špatně!", "Reset za {n} s", "ZRUŠIT", "Paměť hry byla resetována.",
 "Odinstalovat nebo opravit hru", "Soubor setup.exe nebyl ve složce hry nalezen.", "Ukončit hru?", "POKRAČOVAT")
_add("nl", "SPELEN", "LEVELS", "WINKEL", "INSTELLINGEN", "STOPPEN", "TERUG", "KIES LEVEL", "Level", "Munten",
 "Doden", "Levens", "PAUZE", "HERVATTEN", "OPNIEUW", "HOOFDMENU", "LEVEL VOLTOOID", "VOLGENDE",
 "GEHEIM GEVONDEN! +10", "Checkpoint", "KOPEN", "Gekocht", "GEKOZEN", "KIEZEN", "Te weinig munten", "Extra leven",
 "Beschermt tegen één dood", "PERSONAGES", "← → bewegen    SPATIE springen    ESC pauze", "Vergrendeld", "JA", "NEE",
 "Terug naar het hoofdmenu? Levelvoortgang gaat verloren.", "Wereld", "HOP MUSHROOM INSTELLINGEN", "Taal", "Resolutie",
 "Volledig scherm", "Geluid", "Volume", "Aan", "Uit", "OPSLAAN", "Instellingen opgeslagen.", "GEHEUGEN RESETTEN",
 "Los de som op om het geheugen te resetten:", "Antwoord", "Fout!", "Reset over {n} s", "ANNULEREN", "Het spelgeheugen is gereset.",
 "Spel verwijderen of herstellen", "setup.exe niet gevonden in de spelmap.", "Spel afsluiten?", "DOORGAAN")
_add("tr", "OYNA", "BÖLÜMLER", "MAĞAZA", "AYARLAR", "ÇIKIŞ", "GERİ", "BÖLÜM SEÇ", "Bölüm", "Altın",
 "Ölüm", "Can", "DURAKLATILDI", "DEVAM ET", "YENİDEN BAŞLA", "ANA MENÜ", "BÖLÜM TAMAMLANDI", "İLERİ",
 "SIR BULUNDU! +10", "Kontrol noktası", "SATIN AL", "Satın alındı", "SEÇİLDİ", "SEÇ", "Yetersiz altın", "Ekstra can",
 "Bir ölümden korur", "KARAKTERLER", "← → hareket    BOŞLUK zıpla    ESC duraklat", "Kilitli", "EVET", "HAYIR",
 "Ana menüye dönülsün mü? Bölüm ilerlemesi kaybolacak.", "Dünya", "HOP MUSHROOM AYARLARI", "Dil", "Çözünürlük",
 "Tam ekran", "Ses", "Ses düzeyi", "Açık", "Kapalı", "KAYDET", "Ayarlar kaydedildi.", "BELLEĞİ SIFIRLA",
 "Belleği sıfırlamak için işlemi çöz:", "Sonuç", "Yanlış!", "{n} sn içinde sıfırlanır", "İPTAL", "Oyun belleği sıfırlandı.",
 "Oyunu kaldır veya onar", "Oyun klasöründe setup.exe bulunamadı.", "Oyundan çıkılsın mı?", "DEVAM")

WORLDS = {
 "pl": "Las|Pustynia|Jaskinie|Góry|Lodowiec|Bagno|Wulkan|Nocny las|Plaża|Niebo",
 "en": "Forest|Desert|Caves|Mountains|Ice|Swamp|Volcano|Night Forest|Beach|Sky",
 "de": "Wald|Wüste|Höhlen|Berge|Eis|Sumpf|Vulkan|Nachtwald|Strand|Himmel",
 "fr": "Forêt|Désert|Grottes|Montagnes|Glace|Marais|Volcan|Forêt nocturne|Plage|Ciel",
 "es": "Bosque|Desierto|Cuevas|Montañas|Hielo|Pantano|Volcán|Bosque nocturno|Playa|Cielo",
 "it": "Foresta|Deserto|Grotte|Montagne|Ghiaccio|Palude|Vulcano|Foresta notturna|Spiaggia|Cielo",
 "pt": "Floresta|Deserto|Cavernas|Montanhas|Gelo|Pântano|Vulcão|Floresta noturna|Praia|Céu",
 "zh": "森林|沙漠|洞穴|山脉|冰原|沼泽|火山|夜林|海滩|天空",
 "uk": "Ліс|Пустеля|Печери|Гори|Лід|Болото|Вулкан|Нічний ліс|Пляж|Небо",
 "ru": "Лес|Пустыня|Пещеры|Горы|Лёд|Болото|Вулкан|Ночной лес|Пляж|Небо",
 "cs": "Les|Poušť|Jeskyně|Hory|Led|Bažina|Sopka|Noční les|Pláž|Nebe",
 "nl": "Bos|Woestijn|Grotten|Bergen|IJs|Moeras|Vulkaan|Nachtbos|Strand|Lucht",
 "tr": "Orman|Çöl|Mağaralar|Dağlar|Buz|Bataklık|Volkan|Gece Ormanı|Plaj|Gökyüzü",
}

def tr(lang: str, key: str, **kw) -> str:
    s = _T.get(lang, _T["en"]).get(key) or _T["en"].get(key, key)
    return s.format(**kw) if kw else s

def world_name(lang: str, idx: int) -> str:
    return WORLDS.get(lang, WORLDS["en"]).split("|")[idx % 10]
