package week_03;
public class frm_RSA extends CryptoForm {
    public frm_RSA(){super("RSA","3.2 · RSA","RSA-OAEP SHA-256 / MGF1-SHA256 · 2048 hoặc 3072 bit");}
    public static void main(String[] args){Ui.launch(frm_RSA::new);}
}
