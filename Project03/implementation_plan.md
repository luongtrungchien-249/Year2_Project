# Kế hoạch triển khai: Robot AI KidBot - Bạn Đồng Hành Học Tập

Dự án này sẽ tạo ra một ứng dụng giả lập (Web Simulator & Dashboard) trực quan cho **KidBot** — một sản phẩm robot AI thực tế dành cho trẻ em. Ứng dụng web này giúp trình diễn đầy đủ cách hoạt động của robot thực tế, từ quét camera nhận diện vật thể, phản hồi giọng nói cá nhân hóa theo độ tuổi, trò chơi giáo dục và giao diện quản lý dành cho phụ huynh.

---

## 🎯 Mục tiêu và Ý tưởng Thiết kế

Giao diện web của chúng ta sẽ mang phong cách **Premium & Futuristic**, kết hợp Glassmorphism, các tông màu nổi bật (Hồng neon, Tím, Xanh ngọc, Vàng ấm) thân thiện với trẻ em nhưng vẫn đậm chất công nghệ AI. 

Ứng dụng sẽ bao gồm 4 khu vực chính:
1. **🤖 KidBot Simulator (Mô phỏng Robot):** 
   - Robot 2D/3D tương tác sống động (mắt chớp, biểu cảm thay đổi khi nói/nghe, chuyển động mượt mà).
   - Tích hợp **Webcam thực tế** và sử dụng mô hình AI **TensorFlow.js COCO-SSD** để nhận diện vật thể ngay trong trình duyệt theo thời gian thực!
   - Nếu không có webcam, cung cấp một **Virtual Playroom** (Phòng chơi ảo) với các đồ vật mẫu (quả chuối, cái cốc, cuốn sách, đồ chơi...) để bé bấm chọn và "đưa trước camera".
   - Công nghệ **Text-to-Speech (TTS)** bằng Web Speech API phát ra giọng đọc thân thiện (tiếng Việt & tiếng Anh).
2. **👤 Cá nhân hóa Profile (Học sinh):**
   - Lựa chọn 3 hồ sơ mẫu (Nhóc Minh 3-5 tuổi, Bé Lan 6-8 tuổi, Cu Tuấn 9-12 tuổi).
   - Nội dung giải thích của AI sẽ tự động thay đổi theo độ tuổi:
     - *Nhóc Minh (3-5):* Giải thích siêu đơn giản, tập trung vào âm thanh vật thể, từ vựng cơ bản và ngôn ngữ biểu cảm dễ thương.
     - *Bé Lan (6-8):* Dạy cả tiếng Anh, kể câu chuyện ngắn liên quan tới vật thể đó, học chữ cái.
     - *Cu Tuấn (9-12):* Giải thích nguyên lý khoa học, sự thật thú vị về vật thể, câu đố tiếng Anh nâng cao.
3. **📊 Dashboard Phụ huynh (Parent Reports):**
   - Biểu đồ thống kê từ vựng đã học theo danh mục (Động vật, Đồ dùng, Trái cây...) bằng Chart.js.
   - Nhật ký học tập của bé (các vật thể đã quét kèm hình ảnh và thời gian).
   - Gợi ý AI (AI Insights) phân tích sở thích và đưa ra khuyến nghị giáo dục cho cha mẹ.
   - Cài đặt thời gian sử dụng giới hạn trong ngày (Screen Time limits).
4. **🎮 Game Center (Trò chơi & Thử thách):**
   - Thử thách "Truy tìm vật thể": Robot yêu cầu bé tìm một vật cụ thể (ví dụ: "Con hãy tìm một cái cốc/cup nhé"). Bé đưa vật thể đó lên camera để hoàn thành nhiệm vụ và nhận huy hiệu.
   - Trò chơi trắc nghiệm phát âm và kiểm tra từ vựng.

---

## 🛠️ Thiết kế Kiến trúc Mã nguồn

Ứng dụng sẽ được xây dựng bằng **HTML5, Vanilla CSS (Glassmorphism & CSS Animations), và Modern JavaScript**.

```
Project02/
├── index.html            # Cấu trúc giao diện chính (SPA layout với Navigation)
├── style.css             # Hệ thống thiết kế (Design Tokens, Animations, Styles)
├── app.js                # Quản lý trạng thái ứng dụng (Active Profile, Routing)
├── modules/
│   ├── robot.js          # Điều khiển biểu cảm Robot (SVG), TTS & sinh lời thoại AI
│   ├── vision.js         # Xử lý Camera & TensorFlow.js COCO-SSD Object Detection
│   ├── parent.js         # Dashboard cho phụ huynh, biểu đồ Chart.js & Quản lý cài đặt
│   └── game.js           # Engine các trò chơi "Truy tìm vật thể" & "Trắc nghiệm"
└── assets/               # Hình ảnh và âm thanh mô phỏng (hiệu ứng bíp, chúc mừng)
```

---

## 📝 Chi tiết triển khai các Thành phần

### 1. Mô phỏng Robot (Robot Simulator)
- Tạo một thiết kế Robot đáng yêu bằng SVG lồng trong HTML. Robot sẽ có:
  - Mắt LED (có thể chớp, chuyển hình trái tim khi vui, hình dấu hỏi khi đang suy nghĩ).
  - Miệng là thanh sóng âm (audio waveform) nhấp nháy động khi robot đang "nói" (TTS).
  - Thân robot bay lơ lửng nhẹ nhàng bằng CSS `keyframe` animation.
- Tích hợp giọng nói TTS tiếng Việt/tiếng Anh bằng `window.speechSynthesis`.

### 2. Mô-đun Nhận diện Vật thể (Object Detection)
- Nhập thư viện TensorFlow.js và COCO-SSD qua CDN để nhận diện các vật thể thông dụng (cup, bottle, book, banana, apple, keyboard, mouse, cell phone...).
- Thiết kế khung camera có quét tia laser màu xanh lá cây, tạo cảm giác công nghệ cao.
- **Tính năng Phụ trợ (Fallback):** Một ngăn kéo "Đồ chơi ảo" để người dùng không có webcam hoặc không muốn bật camera vẫn có thể kéo/thả hoặc click chọn đồ vật để giả lập quá trình quét của robot.

### 3. Log cá nhân hóa theo độ tuổi (Personalized LLM Prompt Engine)
- Khi nhận diện được một vật thể (ví dụ: "banana" - quả chuối), dựa vào profile đang chọn để sinh nội dung:
  - **Nhóc Minh (3 tuổi):** *"A! Đây là quả chuối chín vàng ươm đấy bé Minh ơi! Chuối ngọt lịm và rất tốt cho sức khỏe. Bé nói cùng robot nào: 'Chuối!'"*
  - **Bé Lan (7 tuổi):** *"Đây là quả chuối, tiếng Anh gọi là 'banana' (/bəˈnæn.ə/). Chuối chứa nhiều kali giúp bé thông minh hơn đấy. Bé có muốn nghe một câu chuyện ngắn về chú khỉ thích ăn chuối không?"*
  - **Cu Tuấn (10 tuổi):** *"Bạn đã quét quả chuối (banana). Về mặt sinh học, cây chuối thực chất là một loại thảo mộc khổng lồ chứ không phải là thân gỗ. Chuối là nguồn cung cấp Kali và Vitamin B6 tuyệt vời cho não bộ lúc học bài đấy!"*

### 4. Báo cáo phụ huynh (Dashboard)
- Sử dụng Chart.js để vẽ biểu đồ hình tròn (Pie chart) về các nhóm từ vựng bé đã học.
- Bảng lịch sử quét vật thể dạng Timeline đẹp mắt.
- Phần gợi ý cá nhân hóa dựa trên lịch sử hoạt động của bé.

---

## 🏁 Kế hoạch Xác minh và Kiểm thử

### Kiểm thử thủ công:
1. Đăng ký/chuyển đổi giữa các profile (Minh, Lan, Tuấn) và kiểm tra xem giọng nói, tốc độ nói và nội dung giải thích có thay đổi tương ứng hay không.
2. Kiểm tra tính năng bật Camera và nhận diện vật thể thực tế (đưa điện thoại, cốc nước, hoặc cuốn sách trước webcam).
3. Kiểm tra chế độ "Virtual Playroom" khi không cấp quyền camera.
4. Trải nghiệm game "Truy tìm vật thể" để xem logic ghi nhận điểm số và mở khóa huy hiệu.
5. Kiểm tra tính phản hồi (Responsive) của giao diện trên máy tính và điện thoại.

---

## 🙋 Câu hỏi dành cho bạn

> [!IMPORTANT]
> Vui lòng cho biết ý kiến của bạn về các điểm sau:
> 1. Bạn có muốn sử dụng trực tiếp **webcam** thông qua thư viện nhận diện thời gian thực TensorFlow.js hay chỉ cần giả lập bằng hình ảnh tải lên/chọn đồ vật có sẵn? (Tôi khuyên chọn phương án kết hợp cả hai: Mặc định dùng webcam thời gian thực, có nút chuyển sang đồ vật ảo để trải nghiệm dễ dàng hơn).
> 2. Bạn có muốn thêm tính năng **nhận diện giọng nói (STT)** để bé có thể nói chuyện tương tác trực tiếp với robot không? (Ví dụ: Bé trả lời "Quả chuối" hoặc nói "Kể chuyện đi" thì robot nghe hiểu và phản hồi).
