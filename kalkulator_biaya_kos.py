import streamlit as st

st.set_page_config(
    page_title="Kalkulator Biaya Kos",
    layout="wide",
)


REFERENSI_KOTA = {
    "Depok": {"harga_makan": 18000, "tarif_transport_km": 2500, "saran_sewa": 1350000},
    "Bandung": {"harga_makan": 16000, "tarif_transport_km": 2300, "saran_sewa": 1200000},
    "Yogyakarta": {"harga_makan": 14000, "tarif_transport_km": 2000, "saran_sewa": 950000},
    "Jakarta": {"harga_makan": 22000, "tarif_transport_km": 3000, "saran_sewa": 1850000},
}


TARIF_TAMBAHAN = {
    "Listrik Token": 150000,
    "Laundry Kiloan": 120000,
    "Kuota Internet Cadangan": 85000,
    "Air Minum & Kebutuhan Mandi": 110000,
    "Langganan Digital / Hiburan": 65000,
}


def format_rupiah(nominal):
    tanda = "-" if nominal < 0 else ""
    angka = f"{abs(int(nominal)):,}".replace(",", ".")
    return f"{tanda}Rp {angka}"


def hitung_estimasi_bulanan(
    kota_pilihan,
    pemasukan_bulanan,
    sewa_bulanan,
    frekuensi_makan,
    jarak_transport,
    pos_tambahan,
    mode_hemat,
):
    data_kota = REFERENSI_KOTA[kota_pilihan]

    # Makan dihitung untuk 30 hari dalam satu bulan.
    biaya_makan = data_kota["harga_makan"] * frekuensi_makan * 30

    # Transportasi dihitung untuk 22 hari aktif dalam satu bulan.
    if jarak_transport == 0:
        biaya_transport = 0
    elif jarak_transport <= 3:
        biaya_transport = (
            jarak_transport * data_kota["tarif_transport_km"] * 22
        )
    else:
        biaya_transport = int(
            jarak_transport * data_kota["tarif_transport_km"] * 0.85 * 22
        )

    biaya_tambahan = 0
    for nama_biaya in pos_tambahan:
        if nama_biaya in TARIF_TAMBAHAN:
            biaya_tambahan = biaya_tambahan + TARIF_TAMBAHAN[nama_biaya]

    # Mode hemat mengurangi biaya makan dan transportasi.
    if mode_hemat:
        biaya_makan = int(biaya_makan * 0.75)
        biaya_transport = int(biaya_transport * 0.70)

    total_pengeluaran = (
        sewa_bulanan + biaya_makan + biaya_transport + biaya_tambahan
    )
    sisa_anggaran = pemasukan_bulanan - total_pengeluaran

    if pemasukan_bulanan > 0:
        rasio_pengeluaran = (total_pengeluaran / pemasukan_bulanan) * 100
    else:
        rasio_pengeluaran = 0

    return {
        "sewa_kos": sewa_bulanan,
        "biaya_makan": biaya_makan,
        "biaya_transport": biaya_transport,
        "biaya_tambahan": biaya_tambahan,
        "total_pengeluaran": total_pengeluaran,
        "sisa_anggaran": sisa_anggaran,
        "rasio_pengeluaran": rasio_pengeluaran,
    }


def evaluasi_anggaran(rasio_pengeluaran, sisa_anggaran):
    if sisa_anggaran < 0:
        return {
            "level": "error",
            "status": "Defisit",
            "delta": "Melebihi batas pemasukan",
            "pesan": (
                f"Pengeluaran melebihi pemasukan sebesar "
                f"{format_rupiah(abs(sisa_anggaran))}. "
                "Coba cari kamar kos yang lebih terjangkau atau kurangi makan di luar."
            ),
        }
    elif rasio_pengeluaran > 85:
        return {
            "level": "warning",
            "status": "Kritis",
            "delta": "Ruang tabungan kurang dari 15%",
            "pesan": (
                "Anggaran sudah sangat tipis. Aktifkan Mode Hemat atau kurangi "
                "pos tambahan agar masih ada dana darurat."
            ),
        }
    elif rasio_pengeluaran > 65:
        return {
            "level": "info",
            "status": "Terkendali",
            "delta": "Ruang tabungan 15% sampai 35%",
            "pesan": (
                "Struktur pengeluaran cukup seimbang. Pertahankan kebiasaan "
                "mengatur biaya makan dan kebutuhan bulanan."
            ),
        }
    else:
        return {
            "level": "success",
            "status": "Sehat",
            "delta": "Ruang tabungan lebih dari 35%",
            "pesan": (
                "Alokasi biaya masih efisien. Sisa pemasukan dapat disisihkan "
                "untuk tabungan atau dana darurat."
            ),
        }


def buat_proyeksi_berkala(pengeluaran_bulanan, sisa_bulanan, jumlah_bulan):
    if sisa_bulanan > 0:
        tabungan_bulanan = sisa_bulanan
    else:
        tabungan_bulanan = 0

    hasil_proyeksi = []
    for nomor_bulan in range(1, jumlah_bulan + 1):
        hasil_bulan = {
            "Bulan": f"Bulan {nomor_bulan:02d}",
            "Akumulasi Pengeluaran": pengeluaran_bulanan * nomor_bulan,
            "Akumulasi Tabungan": tabungan_bulanan * nomor_bulan,
        }
        hasil_proyeksi.append(hasil_bulan)

    return hasil_proyeksi


with st.sidebar:
    st.header("Parameter Anggaran")
    st.caption("Sesuaikan profil tempat tinggal dan kebutuhan harian.")

    kota = st.selectbox("Kota Tempat Tinggal", list(REFERENSI_KOTA))
    pemasukan = st.number_input(
        "Pemasukan / Uang Saku per Bulan (Rp)",
        min_value=500000,
        max_value=50000000,
        value=3000000,
        step=100000,
    )
    sewa = st.number_input(
        "Biaya Sewa Kos per Bulan (Rp)",
        min_value=300000,
        max_value=15000000,
        value=REFERENSI_KOTA[kota]["saran_sewa"],
        step=50000,
    )
    makan_hari = st.slider("Frekuensi Makan di Luar per Hari", 1, 3, 2)
    jarak = st.slider("Jarak Transportasi Harian (km)", 0, 30, 6)
    tambahan = st.multiselect(
        "Kebutuhan Rutin Tambahan",
        list(TARIF_TAMBAHAN),
        default=[],
    )
    hemat = st.toggle(
        "Aktifkan Mode Hemat",
        help="Menekan biaya konsumsi 25% dan transportasi 30% melalui masak mandiri serta transportasi umum.",
    )
    horizon = st.slider("Horizon Simulasi (Bulan)", 3, 12, 6)

hasil = hitung_estimasi_bulanan(
    kota_pilihan=kota,
    pemasukan_bulanan=pemasukan,
    sewa_bulanan=sewa,
    frekuensi_makan=makan_hari,
    jarak_transport=jarak,
    pos_tambahan=tambahan,
    mode_hemat=hemat,
)
evaluasi = evaluasi_anggaran(
    rasio_pengeluaran=hasil["rasio_pengeluaran"],
    sisa_anggaran=hasil["sisa_anggaran"],
)
proyeksi = buat_proyeksi_berkala(
    pengeluaran_bulanan=hasil["total_pengeluaran"],
    sisa_bulanan=hasil["sisa_anggaran"],
    jumlah_bulan=horizon,
)

st.title("Kalkulator Biaya Kos & Simulasi Anggaran")
st.caption(f"Simulasi biaya hidup bulanan untuk wilayah {kota} dengan horizon proyeksi {horizon} bulan.")

kolom = st.columns(4)
kolom[0].metric(
    "Total Pengeluaran / Bulan",
    format_rupiah(hasil["total_pengeluaran"]),
    f"{hasil['rasio_pengeluaran']:.1f}% dari pemasukan",
    delta_color="inverse",
)
kolom[1].metric(
    "Sisa Anggaran / Bulan",
    format_rupiah(hasil["sisa_anggaran"]),
    evaluasi["status"],
    delta_color="normal" if hasil["sisa_anggaran"] >= 0 else "inverse",
)
kolom[2].metric(
    "Beban Sewa terhadap Pemasukan",
    f"{(hasil['sewa_kos'] / pemasukan) * 100:.1f}%",
    "Batas ideal <= 40%",
    delta_color="off",
)
kolom[3].metric(
    f"Proyeksi Tabungan ({horizon} Bulan)",
    format_rupiah(proyeksi[-1]["Akumulasi Tabungan"]),
    evaluasi["delta"],
    delta_color="off",
)

if evaluasi["level"] == "error":
    st.error(evaluasi["pesan"])
elif evaluasi["level"] == "warning":
    st.warning(evaluasi["pesan"])
elif evaluasi["level"] == "info":
    st.info(evaluasi["pesan"])
else:
    st.success(evaluasi["pesan"])

st.divider()
st.caption(
    "Rumus: total pengeluaran = sewa kos + biaya makan + "
    "biaya transportasi + biaya tambahan."
)

pos = [
    {"Pos Pengeluaran": "Sewa Kos", "Nominal": hasil["sewa_kos"]},
    {"Pos Pengeluaran": "Konsumsi", "Nominal": hasil["biaya_makan"]},
    {"Pos Pengeluaran": "Transportasi", "Nominal": hasil["biaya_transport"]},
    {"Pos Pengeluaran": "Tambahan Rutin", "Nominal": hasil["biaya_tambahan"]},
]

st.subheader("Komposisi Pengeluaran Bulanan")

data_grafik = []
for item in pos:
    data_grafik.append({
        "Pos Pengeluaran": item["Pos Pengeluaran"],
        "Biaya (Rp)": item["Nominal"],
    })

st.bar_chart(
    data_grafik,
    x="Pos Pengeluaran",
    y="Biaya (Rp)",
)

tabel_kiri, tabel_kanan = st.columns(2)
rincian = [
]
for item in pos:
    if hasil["total_pengeluaran"] > 0:
        porsi_pengeluaran = (
            item["Nominal"] / hasil["total_pengeluaran"]
        ) * 100
    else:
        porsi_pengeluaran = 0

    rincian.append({
        "Pos Pengeluaran": item["Pos Pengeluaran"],
        "Estimasi Bulanan": format_rupiah(item["Nominal"]),
        "Porsi (%)": f"{porsi_pengeluaran:.1f}%",
    })
simulasi = []
for baris in proyeksi:
    simulasi.append(
        {
            "Periode": baris["Bulan"],
            "Akumulasi Pengeluaran": format_rupiah(
                baris["Akumulasi Pengeluaran"]
            ),
            "Akumulasi Tabungan": format_rupiah(
                baris["Akumulasi Tabungan"]
            ),
        }
    )

with tabel_kiri:
    with st.container(border=True):
        st.subheader("Rincian Pos Pengeluaran")
        st.dataframe(rincian, use_container_width=True, hide_index=True)

with tabel_kanan:
    with st.container(border=True):
        st.subheader("Tabel Simulasi Berkala")
        st.dataframe(simulasi, use_container_width=True, hide_index=True)