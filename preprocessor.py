import streamlit as st
import re
import pandas as pd

@st.cache_data
def preprocess(data):
    pattern = r'\d{1,2}/\d{1,2}/\d{2,4},\s\d{1,2}:\d{2}\s?(?:AM|PM|am|pm)?\s-\s'
    
    messages = re.split(pattern, data)[1:] 
    dates = re.findall(pattern, data)
    
    if len(messages) == 0:
        return pd.DataFrame()
        
    df = pd.DataFrame({'user_message': messages, 'message_date': dates})
    
    df['message_date'] = df['message_date'].apply(lambda x: x.strip(' - '))
    
    df['date'] = pd.to_datetime(df['message_date'], format='mixed', dayfirst=True)
    
    users = []
    messages = []
    for message in df['user_message']:
        entry = re.split('([\w\W]+?):\s', message, maxsplit=1)
        if len(entry) > 2: 
            users.append(entry[1])
            messages.append(entry[2])
        else:
            users.append('group_notification')
            messages.append(entry[0])

    df['user'] = users
    df['message'] = messages
    df.drop(columns=['user_message', 'message_date'], inplace=True)
    
    df['only_date'] = df['date'].dt.date
    df['year'] = df['date'].dt.year
    df['month_num'] = df['date'].dt.month
    df['month'] = df['date'].dt.month_name()
    df['day'] = df['date'].dt.day
    df['day_name'] = df['date'].dt.day_name()
    df['hour'] = df['date'].dt.hour
    df['minute'] = df['date'].dt.minute
    
    period = []
    for hour in df['hour']:
        if pd.isna(hour):
            period.append("Unknown")
            continue
        hour = int(hour)
        if hour == 23:
            period.append("23-00")
        elif hour == 0:
            period.append("00-01")
        else:
            period.append(f"{hour}-{hour+1}")
            
    df['period'] = period
    
    return df
