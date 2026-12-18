import streamlit as st
import preprocessor
import helper
import matplotlib.pyplot as plt
import seaborn as sns

st.set_page_config(page_title="WhatsApp Chat Analyzer", page_icon="🕵️", layout="wide")

def local_css(file_name):
    with open(file_name) as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

try:
    local_css("assets/style.css")
except:
    pass

st.sidebar.markdown('<div class="sidebar-title">The Forensic Stream<br><span style="font-size:0.7rem;color:#8c9ea6;font-weight:400;">DIGITAL CURATOR</span></div>', unsafe_allow_html=True)

nav_selection = st.sidebar.radio("Navigation", ["Dashboard", "Chat Insights", "NLP Analysis"], label_visibility="hidden")

st.sidebar.markdown("---")



uploaded_file = st.sidebar.file_uploader("Drop your chat file here", type=["txt"])

if uploaded_file is not None:
    bytes_data = uploaded_file.getvalue()
    data = bytes_data.decode("utf-8")
    df = preprocessor.preprocess(data)

    if df.empty:
         st.error("Error parsing the file. Please ensure it's a valid WhatsApp export.")
         st.stop()

    user_list = df['user'].unique().tolist()
    if 'group_notification' in user_list:
        user_list.remove('group_notification')
    user_list.sort()
    user_list.insert(0, "Overall")
    selected_user = st.sidebar.selectbox("Analysis Scope", user_list)

    if st.sidebar.button("Analyze Chat"):
        
        plt.style.use('dark_background')
        sns.set_theme(style="darkgrid", rc={"axes.facecolor": "#12181b", "figure.facecolor": "#12181b", "text.color": "#e0e0e0", "axes.labelcolor": "#e0e0e0", "xtick.color": "#e0e0e0", "ytick.color": "#e0e0e0"})

        if nav_selection == "Dashboard":
            st.title("Overall Conversation Intel")
            st.markdown("Transform chaotic message histories into actionable intelligence.")

            num_messages, words, num_media, num_links = helper.fetch_stats(selected_user, df)

            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.markdown(f'<div class="metric-container"><div class="metric-label">Total Messages</div><div class="metric-value">{num_messages:,}</div><div class="metric-trend-up">↗ + Analyzed</div></div>', unsafe_allow_html=True)
            with col2:
                st.markdown(f'<div class="metric-container"><div class="metric-label">Total Words</div><div class="metric-value">{words:,}</div><div class="metric-trend-up">↗ + Analyzed</div></div>', unsafe_allow_html=True)
            with col3:
                st.markdown(f'<div class="metric-container"><div class="metric-label">Media Shared</div><div class="metric-value">{num_media:,}</div></div>', unsafe_allow_html=True)
            with col4:
                st.markdown(f'<div class="metric-container"><div class="metric-label">Links Shared</div><div class="metric-value">{num_links:,}</div></div>', unsafe_allow_html=True)

            st.markdown("---")
            
            st.subheader("Media Distribution")
            dist = helper.get_media_distribution(selected_user, df)
            total_media = sum(dist.values())

            col_m1, col_m2 = st.columns((1, 1))
            with col_m1:
                fig, ax = plt.subplots(figsize=(4.5, 3.2))
                ax.pie(dist.values(), labels=dist.keys(), autopct="%0.2f%%",
                       colors=['#1db954', '#34d399', '#115e59'], textprops={'color': "w"},
                       wedgeprops={'linewidth': 1.5, 'edgecolor': '#12181b'})
                fig.patch.set_facecolor('#12181b')
                st.pyplot(fig)
                plt.close(fig)

            with col_m2:
                icons = {'Images': '📸', 'Voice Notes': '🎙️', 'Documents': '📄'}
                colors_map = {'Images': '#1db954', 'Voice Notes': '#34d399', 'Documents': '#115e59'}
                dominant = max(dist, key=dist.get)
                st.markdown(f"""
                <div style="background: linear-gradient(145deg, #1d2529, #171d20); border-radius: 12px; padding: 20px; border: 1px solid #233137; height: 100%; margin-top: 10px;">
                    <div style="font-size:0.8rem; color:#8c9ea6; text-transform:uppercase; letter-spacing:1px; margin-bottom:12px;">Breakdown</div>
                """, unsafe_allow_html=True)
                for label, count in dist.items():
                    pct = (count / total_media * 100) if total_media > 0 else 0
                    color = colors_map[label]
                    st.markdown(f"""
                    <div style="display:flex; align-items:center; margin-bottom:14px;">
                        <span style="font-size:1.4rem; margin-right:10px;">{icons[label]}</span>
                        <div style="flex:1;">
                            <div style="color:#ffffff; font-weight:600; font-size:0.95rem;">{label}</div>
                            <div style="background:#233137; border-radius:4px; height:6px; margin-top:4px;">
                                <div style="background:{color}; width:{pct:.1f}%; height:6px; border-radius:4px;"></div>
                            </div>
                        </div>
                        <div style="text-align:right; margin-left:12px;">
                            <div style="color:#ffffff; font-weight:700; font-size:1rem;">{count:,}</div>
                            <div style="color:#8c9ea6; font-size:0.78rem;">{pct:.1f}%</div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                st.markdown(f"""
                    <div style="margin-top:8px; padding-top:12px; border-top:1px solid #233137; color:#1DB954; font-size:0.85rem; font-weight:600;">
                        🏆 Dominant: {icons.get(dominant,'')} {dominant} ({dist[dominant]:,} files)
                    </div>
                </div>
                """, unsafe_allow_html=True)

        elif nav_selection == "Chat Insights":
            st.title("Activity & Temporal Insights")
            st.markdown("Dive into communication volume, busiest periods, and behavioral timings.")
            
            col_t, col_p = st.columns((2, 1))
            
            with col_t:
                st.subheader("Timeline Analysis")
                timeline = helper.fetch_monthly_timeline(selected_user, df)
                fig, ax = plt.subplots(figsize=(10, 4))
                ax.plot(timeline['time'], timeline['message'], color='#1DB954', linewidth=3, marker='o')
                plt.xticks(rotation=45)
                ax.grid(color='#233137', linestyle='--', linewidth=0.5)
                st.pyplot(fig)
                plt.close(fig)

            with col_p:
                st.subheader("Busiest Month")
                busy_month = helper.fetch_month_activity_map(selected_user, df)
                fig, ax = plt.subplots(figsize=(5, 4))
                ax.bar(busy_month.index, busy_month.values, color='#1DB954')
                plt.xticks(rotation=45)
                st.pyplot(fig)
                plt.close(fig)

            st.markdown("---")
            
            st.subheader("Daily Timeline")
            daily_timeline = helper.fetch_daily_timeline(selected_user, df)
            fig, ax = plt.subplots(figsize=(10, 4))
            ax.plot(daily_timeline['only_date'], daily_timeline['message'], color='#1DB954', linewidth=1)
            plt.xticks(rotation=45)
            ax.grid(color='#233137', linestyle='--', linewidth=0.5)
            st.pyplot(fig)
            plt.close(fig)
            
            st.markdown("---")
            
            st.subheader("Activity Heatmaps")
            user_heatmap = helper.fetch_activity_heatmap(selected_user, df)
            fig, ax = plt.subplots(figsize=(12, 5))
            sns.heatmap(user_heatmap, cmap="Greens", ax=ax)
            st.pyplot(fig)
            plt.close(fig)

            if selected_user == 'Overall':
                st.markdown("---")
                st.subheader("Most Active Users")
                x, new_df = helper.fetch_most_active_users(df)
                fig, ax = plt.subplots(figsize=(8, 4))
                
                col_u1, col_u2 = st.columns(2)
                with col_u1:
                    ax.bar(x.index, x.values, color='#1DB954')
                    plt.xticks(rotation=45)
                    st.pyplot(fig)
                    plt.close(fig)
                with col_u2:
                    st.dataframe(new_df, use_container_width=True)

        elif nav_selection == "NLP Analysis":
            st.title("Natural Language Intelligence")
            st.markdown("Parsing linguistic patterns, sentiment shifts, and symbolic frequencies.")

            col_w, col_l = st.columns((2, 1))
            
            with col_w:
                st.subheader("Semantic Word Cloud")
                df_wc = helper.create_wordcloud(selected_user, df)
                if df_wc is not None:
                    fig, ax = plt.subplots(figsize=(10,6))
                    ax.imshow(df_wc, interpolation='bilinear')
                    ax.axis("off")
                    fig.patch.set_facecolor('#171d20')
                    st.pyplot(fig)
                    plt.close(fig)
                else:
                    st.info("Not enough text to generate Word Cloud.")
            
            with col_l:
                st.subheader("Lexical Trends")
                most_common_df = helper.get_most_common_words(selected_user, df)
                if not most_common_df.empty:
                    st.dataframe(most_common_df, use_container_width=True)

            st.markdown("---")

            col_e1, col_e2 = st.columns((1, 2))
            
            emoji_df, spectrum = helper.emoji_analysis(selected_user, df)
            
            with col_e1:
                st.subheader("Emoji Spectrum")
                filtered_spectrum = {k: v for k, v in spectrum.items() if v > 0}
                if filtered_spectrum:
                    spectrum_colors = ['#1db954', '#34d399', '#f87171', '#374151']
                    fig, ax = plt.subplots(figsize=(5, 5))
                    ax.pie(filtered_spectrum.values(), labels=filtered_spectrum.keys(), autopct="%0.2f%%",
                           colors=spectrum_colors[:len(filtered_spectrum)],
                           textprops={'color': "w"})
                    fig.patch.set_facecolor('#12181b')
                    st.pyplot(fig)
                    plt.close(fig)
                else:
                    st.info("No categorized emojis found in this chat.")
                
            with col_e2:
                st.subheader("Most Frequent Emojis")
                if not emoji_df.empty:
                    st.dataframe(emoji_df.head(10), use_container_width=True)
                else:
                    st.info("No emojis found in this chat.")
                
            st.markdown("---")
            
            st.subheader("Average Sentiment Velocity")
            sentiment_velocity, categorized = helper.sentiment_analysis(selected_user, df)
            
            col_sv1, col_sv2 = st.columns((2,1))
            with col_sv1:
                fig, ax = plt.subplots(figsize=(10, 3))
                ax.plot(sentiment_velocity['only_date'], sentiment_velocity['compound'], color='#34d399')
                ax.fill_between(sentiment_velocity['only_date'], sentiment_velocity['compound'], color='#34d399', alpha=0.3)
                ax.axhline(0, color='gray', linestyle='--')
                plt.xticks(rotation=45)
                st.pyplot(fig)
                plt.close(fig)
                
            with col_sv2:
                st.metric("Positive Comments", categorized["Positive"])
                st.metric("Neutral Comments", categorized["Neutral"])
                st.metric("Negative Comments", categorized["Negative"])
                
else:
    st.markdown("<h1 style='text-align: center; margin-top: 50px;'>WhatsApp Chat Analyzer</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #8c9ea6;'>Transform chaotic message histories into actionable intelligence. Reveal behavioral patterns, sentiment trajectories, and semantic insights with our forensic-grade analysis engine.</p>", unsafe_allow_html=True)
    
    col_d_0, col_d_1, col_d_2 = st.columns((1, 2, 1))
    
    with col_d_1:
         st.markdown("""
         <div style="background-color: #192226; border: 1px dashed #1DB954; padding: 40px; border-radius: 12px; text-align: center; margin-top: 30px;">
             <h3 style="color: white; margin-bottom: 5px;">Drop your chat file in the sidebar</h3>
             <p style="color: #8c9ea6; font-size: 0.9rem;">Open a WhatsApp chat, tap the 3 dots, choose Export chat, select Without media, and upload the .txt file.</p>
         </div>
         """, unsafe_allow_html=True)
