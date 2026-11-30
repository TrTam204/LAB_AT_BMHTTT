package week_03;
public class frm_ECC extends CryptoForm {
    public frm_ECC(){super("ECC","3.3 · ECC","P-256 · ECDH + HKDF-SHA256 + AES-256-GCM");}
    public static void main(String[] args){Ui.launch(frm_ECC::new);}
}
