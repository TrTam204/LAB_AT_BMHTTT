package week_03;
public class frm_ECC_Signature extends CryptoForm {
    public frm_ECC_Signature(){super("ECDSA","3.5 · ECDSA","P-256 · SHA256withECDSA · ký và xác minh chữ ký số");}
    public static void main(String[] args){Ui.launch(frm_ECC_Signature::new);}
}
