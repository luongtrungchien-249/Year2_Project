# Tài liệu Thiết kế Sản phẩm: KidBOT - Bạn Đồng Hành Học Tập

Tài liệu này định nghĩa chi tiết về tầm nhìn, bài toán người dùng, phạm vi tính năng và tiêu chí thành công của dự án **KidBOT** — một sản phẩm robot AI mini thực tế giúp trẻ em nhận diện vật thể và học tập song ngữ.

---

## 1. Products (Sản phẩm)
- **Tên sản phẩm:** KidBOT — Bạn đồng hành học tập thông minh.
- **Loại hình:** Sản phẩm vật lý (Phần cứng Robot AI để bàn) kết hợp Hệ thống phần mềm (Companion App cho phụ huynh + Đám mây AI dịch vụ).
- **Mô tả cốt lõi:** 
  - KidBOT là một robot mini để bàn thông minh, thân thiện, được thiết kế chuyên biệt cho trẻ em từ 3 đến 12 tuổi.
  - **Phần cứng:** Trang bị Camera AI góc rộng (được coi như "đôi mắt" của robot để nhận dạng đồ vật xung quanh), Microphone thu âm tiếng nói của trẻ, Hệ thống Loa để phản hồi, và Màn hình LCD hiển thị biểu cảm khuôn mặt động sinh động (biểu hiện các cảm xúc hân hoan, tò mò, suy nghĩ, chớp mắt).
  - **Phần mềm:** Tích hợp mô hình AI thị giác máy tính (Computer Vision) để nhận dạng đồ vật, Trí tuệ nhân tạo tạo sinh (Generative AI) để trả lời câu hỏi và kể chuyện theo độ tuổi, công nghệ Text-to-Speech (TTS) và Speech-to-Text (STT) tương tác bằng giọng nói tự nhiên của trẻ em.

---

## 2. Context (Hoàn cảnh)
- **Sự phát triển công nghệ vượt trội:** Các mô hình trí tuệ nhân tạo (Generative AI, Large Language Models) và thị giác máy tính chạy trực tiếp trên thiết bị (On-device Edge AI) đã đủ mạnh và tối ưu năng lượng để chạy trên các vi mạch giá rẻ (như Raspberry Pi 5 hoặc Jetson Nano).
- **Xu hướng Giáo dục hiện đại:** Phụ huynh ngày càng đầu tư mạnh mẽ vào các phương pháp giáo dục sớm (Early Childhood Education) kích thích tư duy tự lập, tương tác vật lý trực quan (Phygital/Tangible Learning).
- **Vấn đề xã hội nóng bỏng:** Hiện trạng lạm dụng màn hình phẳng (iPad, điện thoại thông minh) ở trẻ em đang ở mức báo động, dẫn đến các tác động tiêu cực như: suy giảm thị lực (cận thị), hội chứng chậm nói, giảm tương tác xã hội và hạn chế khả năng vận động tinh. Cha mẹ đang khẩn thiết tìm kiếm giải pháp học tập "ít màn hình" (screen-less) nhưng vẫn mang tính tương tác công nghệ cao.

---

## 3. TargetUser (Người dùng mục tiêu)
Sản phẩm hướng tới hai nhóm đối tượng chính với vai trò khác nhau:

- **Phụ huynh (Người mua hàng & Giám sát):**
  - Độ tuổi từ 25 - 45, bận rộn công việc nhưng quan tâm sâu sắc tới việc giáo dục công nghệ lành mạnh cho con.
  - Mong muốn con có thể tự học, tự chơi an toàn tại nhà mà không phụ thuộc vào điện thoại/máy tính bảng.
- **Trẻ em (Người dùng trực tiếp), được chia theo 3 nhóm tuổi tâm sinh lý:**
  - **Nhóm 3 - 5 tuổi (Mầm non):** Giai đoạn phát triển ngôn ngữ mẹ đẻ (tiếng Việt), nhận diện đồ vật cơ bản trong nhà (quả cam, cái cốc, đồ chơi), phát âm theo robot và học các thói quen sinh hoạt tốt.
  - **Nhóm 6 - 8 tuổi (Tiểu học sớm):** Bắt đầu học từ vựng song ngữ (tiếng Anh và tiếng Việt), học chữ cái, ghép vần và nghe kể chuyện tương tác liên quan đến đồ vật quét được.
  - **Nhóm 9 - 12 tuổi (Lớp 4 trở lên):** Khám phá kiến thức khoa học thường thức, lịch sử, các sự thật thú vị đằng sau đồ vật, chơi các trò chơi đố vui tư duy bằng tiếng Anh nâng cao.

---

## 4. UserProblem (Vấn đề của người dùng)

| Đối tượng | Vấn đề / Khó khăn gặp phải |
| :--- | :--- |
| **Trẻ em** | - Học tiếng Anh hoặc nhận biết thế giới qua thẻ giấy (flashcard), sách giáo khoa thông thường rất khô khan và nhanh chán.<br>- Xem các chương trình giáo dục trên TV/iPad mang tính thụ động một chiều, dễ gây mỏi mắt, nghiện thiết bị và mất tập trung vào thế giới thực tế xung quanh. |
| **Phụ huynh** | - Không có đủ thời gian hoặc kiến thức để trả lời hàng trăm câu hỏi "Tại sao?" phát sinh liên tục mỗi ngày của trẻ khi chơi.<br>- Lo lắng về việc trẻ tiếp xúc với nội dung không lành mạnh trên internet khi tự xem điện thoại.<br>- Thiếu công cụ ghi nhận, theo dõi một cách khách quan xem hôm nay con chơi gì, học được từ vựng nào và tiến bộ ra sao. |

---

## 5. CurrentSolution / Existing Issues (Giải pháp hiện tại và Tồn tại)
- **Các ứng dụng di động giáo dục (Monkey Junior, Duolingo Kids, v.v.):**
  - *Tồn tại:* Trẻ vẫn phải nhìn chăm chú vào màn hình cảm ứng, dễ bị xao nhãng chuyển sang Youtube/game, không có tính gắn kết với các đồ vật thực tế xung quanh phòng.
- **Đồ chơi truyền thống (Sách nói, Flashcard điện tử):**
  - *Tồn tại:* Nội dung được lập trình cố định (hardcode), không thể mở rộng kiến thức, không phản hồi thông minh trước giọng nói tự nhiên của trẻ, khiến trẻ nhanh chán chỉ sau 1-2 tuần sử dụng.
- **Loa thông minh phổ thông (Google Home, Alexa, Loa tiếng Việt):**
  - *Tồn tại:* Thiếu camera quét hình ảnh nên không tương tác trực quan qua vật lý được (không thể nói "Đố bé đây là cái gì"). Ngoài ra, ngôn ngữ giải thích quá phức tạp (cho người lớn), không bảo mật quyền riêng tư chuyên biệt cho trẻ em.

---

## 6. Product Opportunity (Cơ hội sản phẩm)
- **Học tập đa giác quan vật lý (Phygital Learning):** Tạo ra một cầu nối độc đáo giữa thế giới thực và ảo. Đồ vật thực tế xung quanh trẻ (như cái bút, quả chuối, quyển sách) chính là học cụ. Robot đóng vai trò là người hướng dẫn AI kết nối thế giới đó lại.
- **Cá nhân hóa theo sở thích (Hyper-Personalization):** Generative AI cho phép tạo ra các câu trả lời và câu chuyện không giới hạn, lồng ghép trực tiếp sở thích cá nhân của từng đứa trẻ (như khủng long, siêu nhân, động vật) để dạy từ vựng mới, làm tăng gấp đôi hiệu quả tiếp thu kiến thức.

---

## 7. ProductGoal (Mục tiêu sản phẩm)
- Xây dựng một Robot AI mini có thiết kế đáng yêu, đóng vai trò như một người bạn thân thiết đồng hành, khơi dậy trí tò mò, khám phá thế giới xung quanh của trẻ.
- Cắt giảm **40% thời gian tiếp xúc màn hình thụ động** của trẻ bằng phương pháp thúc đẩy trẻ vận động, tìm kiếm đồ vật thực tế trong phòng.
- Tạo ra một công cụ quản lý và kết nối hiệu quả cho phụ huynh thông qua báo cáo tiến độ học tập tự động hàng ngày.

---

## 8. MVP Scope (Phạm vi sản phẩm khả thi tối thiểu)
Trong phiên bản MVP này, sản phẩm sẽ tập trung giả lập các tính năng cốt lõi trên nền tảng Web Simulator trực quan cao cấp để phụ huynh và nhà đầu tư có thể trải nghiệm trực tiếp:
1. **Mô phỏng Robot vật lý:** Robot SVG tương tác (chớp mắt, cử động miệng, biểu lộ 5 trạng thái cảm xúc: Vui vẻ, Tò mò, Đang suy nghĩ, Chào đón, Chúc mừng). Tích hợp Text-to-Speech phát giọng đọc ngọt ngào, gần gũi.
2. **Nhận dạng đồ vật bằng Camera AI:** Nhận diện thời gian thực qua webcam máy tính bằng TensorFlow.js COCO-SSD đối với 80+ đồ vật quen thuộc trong phòng (sách, bút, cốc, táo, chuối, gấu bông, chuột, bàn phím...).
3. **Phòng chơi ảo (Virtual Playroom):** Danh sách đồ chơi dạng thẻ emoji động để click/kéo thả giả lập quá trình quét camera (dành cho người dùng không có webcam hoặc thiết bị di động).
4. **Hệ thống Cá nhân hóa:** Thiết lập sẵn 3 Hồ sơ trẻ em mẫu (Minh 3 tuổi - học từ đơn giản, Lan 7 tuổi - học song ngữ + truyện ngắn, Tuấn 10 tuổi - giải nghĩa khoa học + đố vui).
5. **Dashboard Phụ huynh:** Hiển thị biểu đồ từ vựng bé học theo nhóm chủ đề bằng Chart.js, Timeline lịch sử quét vật thể thực tế, Bảng cài đặt thời gian chơi (Screen Time limit) và Trình tạo AI Insights cho bố mẹ.
6. **Khu trò chơi tương tác:**
   - Game "Truy tìm vật thể" (Scavenger Hunt): Robot ra đề bài -> Bé tìm vật thể đưa lên camera -> Robot xác nhận và thưởng điểm.
   - Game "Đố vui từ vựng": Trắc nghiệm lựa chọn từ tiếng Anh đúng của các vật thể đã học.
7. **Nhận diện giọng nói STT:** Tích hợp Speech-to-Text cơ bản để bé trả lời bằng giọng nói trực tiếp với robot.

---

## 9. Non-goals (Các mục tiêu nằm ngoài phạm vi)
- Nghiên cứu chế tạo khuôn đúc nhựa công nghiệp, thiết kế vi mạch điện tử phần cứng thực tế (chỉ dừng ở mức đề xuất kiến trúc SoC và vỏ ABS an toàn).
- Nhận diện các vật thể quá phức tạp, không nằm trong danh mục huấn luyện an toàn cho trẻ em (hóa chất, dao kéo sắc nhọn - hệ thống sẽ đưa ra cảnh báo an toàn).
- Lưu trữ dữ liệu lớn trên máy chủ đám mây (toàn bộ dữ liệu của giả lập này sẽ chạy local trên trình duyệt và lưu ở LocalStorage).

---

## 10. Success Criteria (Tiêu chí thành công)
- **Độ tin cậy của AI:** Mô hình nhận diện vật thể hoạt động mượt mà với độ trễ phản hồi giọng nói dưới 1.5 giây, độ chính xác nhận diện > 85% trong điều kiện ánh sáng phòng bình thường.
- **Mức độ tương tác:** Trẻ có thể tự chơi độc lập và hoàn thành tối thiểu 3 nhiệm vụ tìm kiếm vật thể mà không cần cha mẹ can thiệp kỹ thuật.
- **Trải nghiệm thị giác (UI/UX):** Giao diện đạt chuẩn Premium, kết hợp Glassmorphic bóng bẩy, thu hút trẻ em và tạo cảm giác một sản phẩm công nghệ đắt tiền.
