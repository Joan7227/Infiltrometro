import streamlit as st
import pandas as pd
from supabase import create_client

st.set_page_config(page_title="Infiltrômetro Online", page_icon="💧", layout="wide")

SUPABASE_URL = "https://docmdkbagwzcxboelscf.supabase.co"
SUPABASE_KEY = "sb_publishable_SvEkaQAMDDZ3fIxJqFITWg_A2RLvMfG"

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

st.title("💧 Painel do Infiltrômetro")
st.write("Monitoramento científico em tempo real")


def get_data_leituras():
    """Busca as leituras básicas (Altura, Temp, Nível)"""
    response = supabase.table("view_infiltrometro").select("*").execute()
    df = pd.DataFrame(response.data)
    if not df.empty:
        df['created_at'] = pd.to_datetime(df['created_at'])
        df = df.rename(columns={
            'created_at': 'Horário',
            'altura_agua_cm': 'Altura da Água (cm)',
            'temperatura_agua': 'Temperatura (°C)',
            'nivel_percent': 'Nível (%)',
            'distancia_ultrassom': 'Distância (cm)'
        })
        df = df.sort_values('Horário', ascending=True)
    return df

def get_data_taxa():
    """Busca a velocidade de infiltração calculada pela nova View"""
    try:
        response = supabase.table("view_taxa_infiltracao").select("*").execute()
        df = pd.DataFrame(response.data)
        if not df.empty:
            df['Horário'] = pd.to_datetime(df['Horário'])
            df = df.sort_values('Horário', ascending=True)
        return df
    except:
        return pd.DataFrame()


try:
    data = get_data_leituras()
    taxa_data = get_data_taxa()

    if not data.empty:
        ultima_linha = data.iloc[-1]
        
        c1, c2, c3 = st.columns(3)
        c1.metric("Nível Atual", f"{ultima_linha['Altura da Água (cm)']} cm")
        c2.metric("Temperatura", f"{ultima_linha['Temperatura (°C)']} °C")
        c3.metric("Preenchimento do Tubo", f"{int(ultima_linha['Nível (%)'])}%")

        st.divider() 

        col_graf1, col_graf2 = st.columns(2)

        with col_graf1:
            st.subheader("📉 Variação do Nível (Altura)")
            st.line_chart(data=data, x="Horário", y="Altura da Água (cm)")

        with col_graf2:
            st.subheader("🚀 Velocidade de Infiltração")
            if not taxa_data.empty:
                st.bar_chart(data=taxa_data, x="Horário", y="Velocidade (cm/min)")
                v_atual = taxa_data.iloc[-1]['Velocidade (cm/min)']
                st.caption(f"Taxa atual: {v_atual} cm/min")
            else:
                st.info("Aguardando mais dados para calcular a velocidade...")

        st.divider()

        st.subheader("🌡️ Estabilidade Térmica da Água")
        st.area_chart(data=data, x="Horário", y="Temperatura (°C)")
        
        with st.expander("📂 Ver histórico completo de dados"):
            st.write(data)

    else:
        st.warning("Nenhum dado encontrado. Ligue o ESP32 ou insira dados manuais no Supabase.")

except Exception as e:
    st.error(f"Erro ao processar painel: {e}")

if st.button('🔄 Atualizar Agora'):
    st.rerun()