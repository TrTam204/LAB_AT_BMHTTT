package week_03;
public class frm_RSA_AES extends CryptoForm {
    public frm_RSA_AES(){super("RSA-AES","3.4 · RSA + AES","RSA-2048 OAEP bọc khóa phiên · AES-256-GCM mã hóa văn bản");}
    public static void main(String[] args){Ui.launch(frm_RSA_AES::new);}
}
