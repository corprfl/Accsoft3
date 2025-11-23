# app.py - Manager.io Lite PRO
import streamlit as st
import pandas as pd
from io import BytesIO
from fpdf import FPDF
import plotly.express as px

st.set_page_config(page_title="Manager.io Lite PRO", layout="wide")
st.title("📊 Manager.io Lite PRO - Full Accounting Suite")

# ===== Session State =====
if 'coa_df' not in st.session_state:
    st.session_state.coa_df = pd.DataFrame(columns=['No Akun','Nama Akun','Tipe'])
if 'jurnal_df' not in st.session_state:
    st.session_state.jurnal_df = pd.DataFrame(columns=['Tanggal','No Ref','Keterangan','Akun Debit','Debit','Akun Kredit','Kredit'])

# ===== Sidebar Menu =====
menu = st.sidebar.radio("Menu", ["Dashboard", "Import COA", "Import Jurnal", "CRUD Jurnal", "Buku Besar", "Laporan Neraca/Laba Rugi", "Export Jurnal"])

# ===== Dashboard =====
if menu == "Dashboard":
    st.subheader("📌 Dashboard")
    st.write(f"Total COA: {len(st.session_state.coa_df)}")
    st.write(f"Total Jurnal: {len(st.session_state.jurnal_df)}")
    if not st.session_state.jurnal_df.empty:
        total_debit = st.session_state.jurnal_df['Debit'].sum()
        total_kredit = st.session_state.jurnal_df['Kredit'].sum()
        st.write(f"Total Debit: {total_debit:.2f}, Total Kredit: {total_kredit:.2f}")

        # Grafik Debit/Kredit per Bulan
        st.write("### Grafik Debit/Kredit Bulanan")
        df_plot = st.session_state.jurnal_df.copy()
        df_plot['Bulan'] = pd.to_datetime(df_plot['Tanggal']).dt.to_period('M').astype(str)
        df_sum = df_plot.groupby('Bulan')[['Debit','Kredit']].sum().reset_index()
        fig = px.bar(df_sum, x='Bulan', y=['Debit','Kredit'], barmode='group', title="Total Debit & Kredit per Bulan")
        st.plotly_chart(fig)

# ===== Import COA =====
elif menu == "Import COA":
    st.subheader("Import COA dari Excel")
    coa_file = st.file_uploader("Pilih file COA Excel", type=["xlsx"])
    if coa_file:
        coa_df = pd.read_excel(coa_file)
        st.session_state.coa_df = coa_df
        st.success("✅ COA berhasil diimport")
        st.dataframe(coa_df)

# ===== Import Jurnal =====
elif menu == "Import Jurnal":
    st.subheader("Import Jurnal dari Excel")
    jurnal_file = st.file_uploader("Pilih file Jurnal Excel", type=["xlsx"])
    if jurnal_file:
        jurnal_df = pd.read_excel(jurnal_file)
        st.session_state.jurnal_df = jurnal_df
        st.success("✅ Jurnal berhasil diimport")
        st.dataframe(jurnal_df)

# ===== CRUD Jurnal =====
elif menu == "CRUD Jurnal":
    st.subheader("Tambah / Edit / Hapus Jurnal")
    df = st.session_state.jurnal_df

    # Tambah Jurnal
    with st.form("form_jurnal", clear_on_submit=True):
        tanggal = st.date_input("Tanggal")
        no_ref = st.text_input("No Ref")
        keterangan = st.text_input("Keterangan")
        akun_debit = st.selectbox("Akun Debit", st.session_state.coa_df['Nama Akun'].tolist() if not st.session_state.coa_df.empty else [])
        debit = st.number_input("Debit", min_value=0.0, format="%.2f")
        akun_kredit = st.selectbox("Akun Kredit", st.session_state.coa_df['Nama Akun'].tolist() if not st.session_state.coa_df.empty else [])
        kredit = st.number_input("Kredit", min_value=0.0, format="%.2f")
        submitted = st.form_submit_button("Tambah Jurnal")
        if submitted:
            new_row = {'Tanggal': tanggal, 'No Ref': no_ref, 'Keterangan': keterangan,
                       'Akun Debit': akun_debit, 'Debit': debit,
                       'Akun Kredit': akun_kredit, 'Kredit': kredit}
            st.session_state.jurnal_df = pd.concat([st.session_state.jurnal_df, pd.DataFrame([new_row])], ignore_index=True)
            st.success("✅ Jurnal berhasil ditambahkan")

    st.write("### Preview Jurnal")
    edited_df = st.data_editor(df, num_rows="dynamic")
    st.session_state.jurnal_df = edited_df

# ===== Buku Besar =====
elif menu == "Buku Besar":
    st.subheader("Buku Besar Per Akun")
    if st.session_state.jurnal_df.empty:
        st.warning("📌 Tidak ada jurnal")
    else:
        akun_list = st.session_state.coa_df['Nama Akun'].tolist()
        selected_akun = st.selectbox("Pilih Akun", akun_list)
        bb = st.session_state.jurnal_df[(st.session_state.jurnal_df['Akun Debit']==selected_akun) | 
                                        (st.session_state.jurnal_df['Akun Kredit']==selected_akun)]
        st.dataframe(bb)

# ===== Laporan Neraca & Laba Rugi =====
elif menu == "Laporan Neraca/Laba Rugi":
    st.subheader("Laporan Neraca & Laba Rugi")
    if st.session_state.jurnal_df.empty:
        st.warning("📌 Tidak ada jurnal")
    else:
        df = st.session_state.jurnal_df
        # Neraca sederhana
        st.write("### Neraca (Ringkas)")
        neraca = df.groupby('Akun Debit')['Debit'].sum() - df.groupby('Akun Kredit')['Kredit'].sum()
        st.dataframe(neraca.fillna(0))

        # Laba Rugi sederhana
        st.write("### Laba Rugi (Ringkas)")
        pendapatan = df[df['Akun Kredit'].isin(st.session_state.coa_df[st.session_state.coa_df['Tipe']=='Revenue']['Nama Akun'])]['Kredit'].sum()
        beban = df[df['Akun Debit'].isin(st.session_state.coa_df[st.session_state.coa_df['Tipe']=='Expense']['Nama Akun'])]['Debit'].sum()
        laba_rugi = pendapatan - beban
        st.write(f"Pendapatan: {pendapatan:.2f}, Beban: {beban:.2f}, Laba/Rugi: {laba_rugi:.2f}")

# ===== Export Jurnal =====
elif menu == "Export Jurnal":
    st.subheader("Export Jurnal")
    if st.session_state.jurnal_df.empty:
        st.warning("📌 Tidak ada jurnal untuk diexport")
    else:
        df = st.session_state.jurnal_df
        # Export Excel
        excel_buffer = BytesIO()
        with pd.ExcelWriter(excel_buffer, engine='xlsxwriter') as writer:
            df.to_excel(writer, index=False, sheet_name='Jurnal')
            writer.save()
        st.download_button("📥 Download Jurnal Excel", excel_buffer, "jurnal_export.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

        # Export PDF
        pdf_buffer = BytesIO()
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=10)
        pdf.cell(0, 8, "Jurnal Manager.io Lite PRO", ln=True, align='C')
        pdf.ln(4)
        for i, row in df.iterrows():
            line = f"{row['Tanggal']} | {row['No Ref']} | {row['Keterangan']} | {row['Akun Debit']} {row['Debit']:.2f} | {row['Akun Kredit']} {row['Kredit']:.2f}"
            pdf.cell(0, 6, line, ln=True)
        pdf.output(pdf_buffer)
        pdf_buffer.seek(0)
        st.download_button("📥 Download Jurnal PDF", pdf_buffer, "jurnal_export.pdf", "application/pdf")
