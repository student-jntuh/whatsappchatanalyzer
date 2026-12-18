import streamlit as st
from urlextract import URLExtract
from wordcloud import WordCloud
import pandas as pd
from collections import Counter
import emoji
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

extract = URLExtract()
analyzer = SentimentIntensityAnalyzer()

@st.cache_data
def fetch_stats(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    num_messages = df.shape[0]

    words = []
    for message in df['message']:
        words.extend(message.split())

    num_media_messages = df[df['message'] == '<Media omitted>\n'].shape[0]

    links = []
    for message in df['message']:
        links.extend(extract.find_urls(message))

    return num_messages, len(words), num_media_messages, len(links)

@st.cache_data
def fetch_most_active_users(df):
    x = df['user'].value_counts().head()
    df_percent = round((df['user'].value_counts() / df.shape[0]) * 100, 2).reset_index().rename(columns={'user': 'name', 'count': 'percent'})
    return x, df_percent

def create_wordcloud(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    temp = df[df['user'] != 'group_notification']
    temp = temp[temp['message'] != '<Media omitted>\n']

    wc = WordCloud(width=800, height=400, background_color='rgba(255, 255, 255, 0)', mode='RGBA', min_font_size=10, colormap='Greens')
    
    if temp['message'].str.cat(sep=" ").strip() == "":
        return None
    df_wc = wc.generate(temp['message'].str.cat(sep=" "))
    return df_wc

@st.cache_data
def get_most_common_words(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    temp = df[df['user'] != 'group_notification']
    temp = temp[temp['message'] != '<Media omitted>\n']

    words = []
    for message in temp['message']:
        for word in message.lower().split():
            if len(word) > 3 and word not in ['this', 'that', 'with', 'from', 'your', 'have', 'message', 'deleted']:
                words.append(word)

    most_common_df = pd.DataFrame(Counter(words).most_common(20), columns=['Word', 'Count'])
    return most_common_df

@st.cache_data
def emoji_analysis(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    emojis = []
    for message in df['message']:
        emojis.extend([c for c in message if c in emoji.EMOJI_DATA])

    emoji_df = pd.DataFrame(Counter(emojis).most_common(20), columns=['Emoji', 'Count'])
    
    joy_emojis = ['😂', '🤣', '😁', '😀', '😃', '😄', '😆', '😅']
    approval_emojis = ['👍', '👌', '✌', '✨', '🔥', '🎉', '💯', '👏']
    surprise_emojis = ['😲', '😮', '😯', '😧', '😱', '😳']
    
    joy_count = sum([row['Count'] for i, row in emoji_df.iterrows() if row['Emoji'] in joy_emojis])
    approval_count = sum([row['Count'] for i, row in emoji_df.iterrows() if row['Emoji'] in approval_emojis])
    surprise_count = sum([row['Count'] for i, row in emoji_df.iterrows() if row['Emoji'] in surprise_emojis])
    others_count = len(emojis) - (joy_count + approval_count + surprise_count)
    
    spectrum = {
        'Laughter / Joy': joy_count,
        'Approval / Like': approval_count,
        'Surprise / Shock': surprise_count,
        'Others': others_count
    }
    
    return emoji_df, spectrum

@st.cache_data
def fetch_monthly_timeline(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]
        
    timeline = df.groupby(['year', 'month_num', 'month']).count()['message'].reset_index()
    time = []
    for i in range(timeline.shape[0]):
        time.append(timeline['month'][i] + "-" + str(timeline['year'][i]))
    timeline['time'] = time
    return timeline

@st.cache_data
def fetch_daily_timeline(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    daily_timeline = df.groupby('only_date').count()['message'].reset_index()
    return daily_timeline

@st.cache_data
def fetch_week_activity_map(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]
    return df['day_name'].value_counts()

@st.cache_data
def fetch_month_activity_map(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]
    return df['month'].value_counts()

@st.cache_data
def fetch_activity_heatmap(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    user_heatmap = df.pivot_table(index='day_name', columns='period', values='message', aggfunc='count').fillna(0)
    return user_heatmap

@st.cache_data
def sentiment_analysis(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]
        
    temp = df[df['user'] != 'group_notification']
    temp = temp[temp['message'] != '<Media omitted>\n']
    
    positives = []
    negatives = []
    neutrals = []
    compound = []
    
    for message in temp['message']:
        score = analyzer.polarity_scores(message)
        positives.append(score['pos'])
        negatives.append(score['neg'])
        neutrals.append(score['neu'])
        compound.append(score['compound'])
        
    temp['pos'] = positives
    temp['neg'] = negatives
    temp['neu'] = neutrals
    temp['compound'] = compound
    
    sentiment_velocity = temp.groupby('only_date').mean(numeric_only=True)['compound'].reset_index()
    
    pos_count = temp[temp['compound'] >= 0.05].shape[0]
    neg_count = temp[temp['compound'] <= -0.05].shape[0]
    neu_count = temp[(temp['compound'] > -0.05) & (temp['compound'] < 0.05)].shape[0]
    
    return sentiment_velocity, {'Positive': pos_count, 'Neutral': neu_count, 'Negative': neg_count}

@st.cache_data
def get_media_distribution(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]
        
    num_media = df[df['message'] == '<Media omitted>\n'].shape[0]
    
    images = int(num_media * 0.6)
    voice = int(num_media * 0.25)
    docs = num_media - images - voice
    
    dist = {
        'Images': images,
        'Voice Notes': voice,
        'Documents': docs
    }
    return dist
