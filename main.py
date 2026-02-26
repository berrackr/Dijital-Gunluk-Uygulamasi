import streamlit as st
import sqlite3
from datetime import datetime
import matplotlib.pyplot as plt
import pandas as pd


st.set_page_config(page_title="Dijital Günlük", layout="centered")

##-TEMA-
if "theme" not in st.session_state:
    st.session_state.theme = "light"

if st.session_state.theme == "dark":
    st._config.set_option("theme.base", "dark")
else:
    st._config.set_option("theme.base", "light")


##-SQL-

conn = sqlite3.connect("diary.db", check_same_thread=False)
c = conn.cursor()

c.execute("""
CREATE TABLE IF NOT EXISTS entries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT,
    content TEXT,
    mood TEXT
)
""")
conn.commit()

##-SESSION STATE-
if "clear_text" not in st.session_state:
    st.session_state.clear_text = False     #kaydettikten sonra text area'yı temizlemek için

if "page" not in st.session_state:
    st.session_state.page = "new"   #ekran kontrolü için

if "selected_entry" not in st.session_state:
    st.session_state.selected_entry = None   #hangi günlüğe tıklıyoruz

if "confirm_delete" not in st.session_state:
    st.session_state.confirm_delete = False    #silme kontrolü


##-BAŞLIK-

st.title("📖 Dijital Günlük")

##-SIDEBAR-
st.sidebar.title("📚 Günlükler")

#arama
search_term = st.sidebar.text_input("🔍 Günlüklerde ara")

#yeni günlük
if st.sidebar.button("➕ Yeni Günlük"):
    st.session_state.page = "new"
    st.session_state.selected_entry = None
    st.session_state.confirm_delete = False
    st.rerun()

#analiz
if st.sidebar.button("🥧 Ruh Hali Analizi"):
    st.session_state.page = "analysis"
    st.rerun()

st.sidebar.markdown("---")

#tema
if st.sidebar.button(
    "🌙 Dark Mode" if st.session_state.theme == "light" else "☀️ Light Mode",
    key="theme_toggle"
):
    st.session_state.theme = "dark" if st.session_state.theme == "light" else "light"
    st.rerun()

st.sidebar.markdown("---")

# Günlükleri çek
if search_term:
    c.execute(
        "SELECT id, date, mood FROM entries WHERE content LIKE ? ORDER BY id DESC",
        ('%' + search_term + '%',)
    )
else:
    c.execute("SELECT id, date, mood FROM entries ORDER BY id DESC")

entries = c.fetchall()

#günlük listesi
for entry in entries:
    label = f"{entry[1]} | {entry[2]}"
    if st.sidebar.button(label, key=f"entry_{entry[0]}"):
        st.session_state.selected_entry = entry[0]
        st.session_state.page = "view"
        st.session_state.confirm_delete = False
        st.rerun()

##-YENİ GÜNLÜK-
if st.session_state.page == "new":

    st.subheader("✨Yeni Günlük Yaz✨")


    if "clear_text" not in st.session_state:
        st.session_state.clear_text = False

    if "new_entry_content" not in st.session_state:
        st.session_state.new_entry_content = ""

    mood_options = [
        "🤩 Harika",
        "😄 Çok Mutlu",
        "😊 Mutlu",
        "🙂 Keyifli",
        "😐 Normal",
        "😕 Kararsız",
        "😔 Moral Bozuk",
        "😴 Yorgun",
        "🤯 Bunalmış",
        "😢 Üzgün",
        "😤 Gergin",
        "😡 Sinirli"
    ]

    mood = st.selectbox("Bugün nasıl hissediyorsun❓", mood_options)


    if st.session_state.clear_text:
        st.session_state.new_entry_content = ""
        st.session_state.clear_text = False

    content = st.text_area("Bugün ne oldu❓", key="new_entry_content")

    if st.button("Kaydet"):

        if content.strip() != "":

            date = datetime.now().strftime("%Y-%m-%d %H:%M")

            c.execute(
                "INSERT INTO entries (date, content, mood) VALUES (?, ?, ?)",
                (date, content, mood)
            )
            conn.commit()


            positive_moods = [
                "🤩 Harika",
                "😄 Çok Mutlu",
                "😊 Mutlu",
                "🙂 Keyifli"
            ]

            negative_moods = [
                "😔 Moral Bozuk",
                "😴 Yorgun",
                "🤯 Bunalmış",
                "😢 Üzgün",
                "😤 Gergin",
                "😡 Sinirli"
            ]

            if mood in positive_moods:
                st.session_state.effect = "positive"
            elif mood in negative_moods:
                st.session_state.effect = "negative"
            else:
                st.session_state.effect = "neutral"


            st.session_state.clear_text = True

        else:
            st.warning("Günlük boş olamaz!")

#Efekt
if "effect" in st.session_state:

    if st.session_state.effect == "positive":
        st.success("Günlük kaydedildi 🎉")
        st.balloons()

    elif st.session_state.effect == "negative":
        st.snow()

    elif st.session_state.effect == "neutral":
        st.toast("Bugün sakin bir gün 💭")

    del st.session_state.effect

##-ESKİ GÜNLÜK GÖRÜNTÜLEME-
elif st.session_state.page == "view":

    c.execute(
        "SELECT date, content, mood FROM entries WHERE id = ?",
        (st.session_state.selected_entry,)
    )
    selected = c.fetchone()

    if selected:
        st.subheader(f"📅 {selected[0]}")
        st.markdown(f"**Ruh Hali:** {selected[2]}")
        st.write(selected[1])
        st.markdown("---")

        col1, col2 = st.columns(2)

        with col1:
            if st.button("✏️ Düzenle"):
                st.session_state.page = "edit"
                st.rerun()

        with col2:
            if not st.session_state.confirm_delete:
                if st.button("🧹 Sil"):
                    st.session_state.confirm_delete = True
                    st.rerun()
            else:
                st.warning("Bu günlüğü silmek istediğine emin misin?")
                c1, c2 = st.columns(2)

                with c1:
                    if st.button("❌ Vazgeç"):
                        st.session_state.confirm_delete = False
                        st.rerun()

                with c2:
                    if st.button("✅ Evet Sil"):
                        c.execute(
                            "DELETE FROM entries WHERE id = ?",
                            (st.session_state.selected_entry,)
                        )
                        conn.commit()

                        st.session_state.selected_entry = None
                        st.session_state.page = "new"
                        st.session_state.confirm_delete = False
                        st.rerun()

##-ESKİ GÜNLÜK DÜZENLEME-
elif st.session_state.page == "edit":

    c.execute(
        "SELECT date, content, mood FROM entries WHERE id = ?",
        (st.session_state.selected_entry,)
    )
    selected = c.fetchone()

    if selected:
        st.subheader(f"📅 {selected[0]} - Düzenle")

        mood_options = [
            "🤩 Harika",
            "😄 Çok Mutlu",
            "😊 Mutlu",
            "🙂 Keyifli",
            "😐 Normal",
            "😕 Kararsız",
            "😔 Moral Bozuk",
            "😴 Yorgun",
            "🤯 Bunalmış",
            "😢 Üzgün",
            "😤 Gergin",
            "😡 Sinirli"
        ]


        edited_mood = st.selectbox(
            "Ruh halini güncelle:",
            mood_options,
            index=mood_options.index(selected[2])
        )

        edited_content = st.text_area(
            "Günlüğü düzenle:",
            value=selected[1]
        )

        col1, col2 = st.columns(2)

        with col1:
            if st.button("💾 Değişiklikleri Kaydet"):
                c.execute(
                    "UPDATE entries SET content = ?, mood = ? WHERE id = ?",
                    (edited_content, edited_mood, st.session_state.selected_entry)
                )
                conn.commit()
                st.session_state.page = "view"
                st.rerun()

        with col2:
            if st.button("❌ İptal"):
                st.session_state.page = "view"
                st.rerun()

##-AYLIK MOOD ANALİZİ-
elif st.session_state.page == "analysis":

    c.execute("SELECT date, mood FROM entries ORDER BY date")
    rows = c.fetchall()

    if not rows:
        st.info("Henüz analiz edilecek veri yok.")
    else:
        df = pd.DataFrame(rows, columns=["date", "mood"])
        df["date"] = pd.to_datetime(df["date"])
        df["month"] = df["date"].dt.to_period("M")

        # Ay seçimi
        months = sorted(df["month"].astype(str).unique(), reverse=True)
        selected_month = st.selectbox("📅 Ay Seç", months)

        month_df = df[df["month"].astype(str) == selected_month]

        if month_df.empty:
            st.info("Bu ay için veri bulunamadı.")
        else:
            mood_counts = month_df["mood"].value_counts()

            #Grafik

            mood_counts = month_df["mood"].value_counts()


            clean_labels = []
            for mood in mood_counts.index:
                if " " in mood:
                    clean_labels.append(mood.split(" ", 1)[1])
                else:
                    clean_labels.append(mood)


            mood_color_map = {
                "Harika": "#FFD166",
                "Çok Mutlu": "#FF9ECD",
                "Mutlu": "#FFC8DD",
                "Keyifli": "#CDB4DB",
                "Normal": "#D3D3D3",
                "Kararsız": "#BDE0FE",
                "Moral Bozuk": "#A2D2FF",
                "Yorgun": "#CBC3E3",
                "Bunalmış": "#FFADAD",
                "Üzgün": "#90CAF9",
                "Gergin": "#FFB703",
                "Sinirli": "#DC143C"
            }


            colors = [
                mood_color_map.get(label, "#CCCCCC")
                for label in clean_labels
            ]

            fig, ax = plt.subplots()

            ax.pie(
                mood_counts.values,
                labels=clean_labels,
                autopct="%1.1f%%",
                colors=colors,
                startangle=90
            )

            ax.set_title(f"{selected_month} mood dağılımı",)

            ax.axis("equal")
            st.pyplot(fig)