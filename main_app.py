import logging
from repositories import ProductRepository
from services import IPaymentProcessor, ShoppingCart, CashPayment
from models import Product # Diperlukan untuk type hint

# Definisikan LOGGER yang akan digunakan oleh kedua bagian kode
LOGGER = logging.getLogger('MAIN_APP')

class PosApp:
    """Kelas Orchestrator (Aplikasi Utama). Hanya mengkoordinasi flow dan menerapkan DI."""
    def __init__(
        self,
        repository: ProductRepository,
        payment_processor: IPaymentProcessor
    ):
        self.repository = repository
        self.payment_processor = payment_processor
        self.cart = ShoppingCart()
        LOGGER.info("POS Application Initialized.")

    def _display_menu(self):
        LOGGER.info(f"\n--- DAFTAR PRODUK ---")
        # Asumsi: self.repository.get_all() mengembalikan list produk
        for p in self.repository.get_all():
            LOGGER.info(f"[{p.id}] {p.name} - Rp{p.price:,.0f}")

    def _handle_add_item(self):
        product_id = input("Masukkan ID Produk: ").strip().upper()
        product = self.repository.get_by_id(product_id)

        if not product:
            LOGGER.warning("Produk tidak ditemukan.")
            return
            
        # INDENTASI SUDAH BENAR di sini
        try:
            quantity = int(input("Jumlah (default 1): ") or "1")
            if quantity <= 0: raise ValueError
            self.cart.add_item(product, quantity)
            LOGGER.info(f"Berhasil menambahkan {quantity}x {product.name} ke keranjang.")
        except ValueError:
            LOGGER.error("Jumlah tidak valid.")

    def _handle_checkout(self):
        total = self.cart.total_price
        if total == 0:
            LOGGER.warning("Keranjang kosong.")
            return
        
        LOGGER.info(f"\nTotal Belanja: Rp{total:.0f}") 
        
        success = self.payment_processor.process(total)
        
        if success:
            LOGGER.info("TRANSAKSI BERHASIL.")
            self._print_receipt()
            self.cart = ShoppingCart() # Reset cart
        else:
            LOGGER.error("TRANSAKSI GAGAL.")
            
    def _print_receipt(self):
        LOGGER.info("\n--- STRUK PEMBELIAN ---") 
        for item in self.cart.get_items():
            LOGGER.info(f" {item.product.name} x{item.quantity} = Rp{item.subtotal:.0f}")
        LOGGER.info("-------------------------")
        LOGGER.info(f"TOTAL AKHIR: Rp{self.cart.total_price:.0f}")
        LOGGER.info("-------------------------")


# --- TITIK MASUK UTAMA (MAIN ENTRY POINT) ---
if __name__ == "__main__":
    # Setup Logging awal (agar pesan dari LOGGER muncul di console)
    logging.basicConfig(level=logging.INFO, format='%(name)s - %(levelname)s - %(message)s')
    
    # 1. Instantiate Lapisan Data (Perlu data dummy agar bisa diuji)
    # CATATAN: Karena kelas-kelas lain tidak ada, ini hanya placeholder/asumsi
    # Asumsikan ProductRepository dan CashPayment diimpor dengan benar
    
    # Placeholder Dummy Data dan Dependency Injection (DI)
    # Gantikan ini dengan implementasi ProductRepository dan CashPayment Anda yang sesungguhnya
    
    try:
        repo = ProductRepository() 
        payment_method = CashPayment() 
    except NameError:
        print("\n[ERROR FATAL] Harap pastikan file 'repositories.py', 'services.py', dan 'models.py' Anda ada dan memiliki definisi kelas yang benar.")
        exit()


    # 2. Inject Dependencies ke Aplikasi Utama
    app = PosApp(repository=repo, payment_processor=payment_method)

    # 3. Tambahkan loop CLI untuk interaksi
    while True:
        print("\n=========================")
        print("POS System - Menu Utama")
        print("=========================")
        print("1. Tampilkan Produk")
        print("2. Tambah ke Keranjang")
        print("3. Checkout")
        print("4. Keluar")
        print("=========================")
        choice = input("Pilih opsi (1-4): ")
        
        if choice == "1":
            app._display_menu()
        elif choice == "2":
            app._handle_add_item()
        elif choice == "3":
            app._handle_checkout()
        elif choice == "4":
            LOGGER.info("Aplikasi dihentikan.")
            break
        else:
            LOGGER.warning("Pilihan tidak valid.")