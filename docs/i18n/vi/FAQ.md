> Đây là bản dịch có sự hỗ trợ của máy. Bản tiếng Anh là bản có giá trị quyết định.

# Fontes: hỏi và đáp

## Fontes là gì?

Một máy chủ MCP miễn phí, mã nguồn mở (Apache 2.0). Fontes cho phép mọi ứng dụng hỗ trợ Model Context
Protocol (Claude, Codex, Cursor, VS Code, Gemini CLI và các ứng dụng khác) tìm kiếm bản án và
văn bản quy phạm pháp luật trực tiếp trên các trang web của tòa án và cơ quan nhà nước ở 130 phạm vi tài phán và các tòa án
quốc tế, cùng 86 quốc gia khác qua hồ sơ của Lexifina (xem bên dưới). Mọi kết quả đều nêu tên nguồn và dẫn liên kết tới bản gốc.

## Các văn bản có phải là bản chính thức không?

Phần lớn là có, nhưng không phải lúc nào cũng vậy.

- Phần lớn các nguồn do một tòa án, một bộ hoặc một công báo chính thức vận hành.
- Một số văn bản hợp nhất do cơ quan nhà nước công bố nhưng được nêu rõ là không chính thức: chỉ
  công báo chính thức mới là bản xác thực.
- Một số ít nguồn hoàn toàn không phải trang web của nhà nước (ví dụ LexiVox, LawPhil, Maqam,
  Wikisource).

Fontes thêm thông báo "Nguồn không chính thức" vào mọi câu trả lời lấy từ một trong các nguồn này. Trước khi
bạn trích dẫn bất cứ điều gì, hãy kiểm tra bản công bố chính thức. Bảng phạm vi bao quát trong
[README](README.md#phạm-vi-bao-quát) và `list_jurisdictions` nêu tên nguồn của từng phạm vi tài phán.

## Fontes bao quát những phạm vi tài phán nào, và ở mức độ nào?

130 adapter: 113 quốc gia thành viên Liên Hợp Quốc, Hồng Kông, Kosovo, Palestine, Đài Loan, Tòa án DIFC, các tòa án tiểu bang Hoa Kỳ và 11 tòa án và cơ quan quốc tế (như Tòa án Nhân quyền châu Âu, EU, Tòa án Công lý
Quốc tế (ICJ) và WTO).

Phạm vi bao quát khác nhau rất nhiều. Theo một tiêu chí chặt chẽ (các án lệ của tòa án chung cấp cao nhất, hoặc
hiến pháp và các đạo luật chính, được truy cập đầy đủ), 72 trên 130 được tính là đã bao quát.
[COVERAGE.md](../../COVERAGE.md) liệt kê, với từng phạm vi tài phán, những gì Fontes truy cập được, những gì không,
và lý do.

## Tôi có cần khóa API không?

Với hầu hết mọi phạm vi tài phán, không. Một số nguồn cần khóa miễn phí: xem [KEYS.md](KEYS.md).

- **Pháp:** có. Pháp bị tắt cho đến khi bạn đặt `WLM_FR_PISTE_CLIENT_ID` và
  `WLM_FR_PISTE_CLIENT_SECRET`. Các giá trị này lấy từ một tài khoản PISTE miễn phí (piste.gouv.fr) với một
  ứng dụng đã đăng ký Judilibre và Légifrance.
- **Hoa Kỳ:** tùy chọn. Tìm kiếm án lệ hoạt động không cần khóa, nhưng khóa demo dùng chung
  chỉ cho phép khoảng 10 lượt tìm kiếm mỗi ngày cho mỗi địa chỉ IP. Một khóa api.data.gov miễn phí trong
  `WLM_US_GOVINFO_KEY` sẽ nâng giới hạn này.
- **Tòa án tiểu bang Hoa Kỳ:** một phần. Phán quyết của tòa tối cao và tòa phúc thẩm các tiểu bang (`us-states`) lấy từ CourtListener khi bạn đặt `WLM_US_COURTLISTENER_KEY` bằng API token miễn phí của riêng bạn. Tòa án Illinois, South Dakota, Washington, West Virginia, Virginia, Montana, Maine, Iowa, New Mexico, Rhode Island, Quận Columbia, Colorado, Connecticut, Ohio, Wyoming và Delaware được đọc trực tiếp từ trang của tòa, còn các quyết định cũ hơn lấy từ bản ghi của Lexifina, không cần khóa. CourtListener do tổ chức phi lợi nhuận Free Law Project vận hành; đây không phải nguồn chính thức, và mọi câu trả lời đều nêu rõ điều đó.
- **New Zealand:** tùy chọn. Không có khóa, luật New Zealand vẫn trả lời từ bản ghi của Lexifina như trước. Với `WLM_NZ_LEGISLATION_KEY` (khóa miễn phí của riêng bạn từ Parliamentary Counsel Office, gửi email tới contact@pco.govt.nz), Fontes đọc từ legislation.govt.nz. Khóa mang tính cá nhân và chỉ được gửi tới trang đó và API của trang.
- **New Zealand, phán quyết của tòa án:** tùy chọn. Với `WLM_NZ_OPENLAW_KEY` (khóa miễn phí của riêng bạn từ https://www.openlaw.nz/api-key), Fontes có thể tìm kiếm và đọc các phán quyết của tòa án New Zealand từ OpenLaw NZ. Điều khoản của OpenLaw được áp dụng, việc sử dụng không vì mục đích thương mại, và nguồn không chính thức. Bản sao kết thúc vào tháng 1 năm 2024 (kháng cáo ACC tại District Court: tháng 8 năm 2019). Khóa chỉ được gửi tới api.openlaw.nz.
- **Luật New York:** tùy chọn. New York cần khóa miễn phí riêng của bạn từ trang NY Senate Open Legislation (legislation.nysenate.gov). Đặt khóa làm `WLM_US_NY_KEY` thì Fontes đọc các đạo luật New York từ trang đó; không có khóa, chúng vẫn được trả lời từ hồ sơ của Lexifina. Khóa được gửi trong địa chỉ web tới legislation.nysenate.gov, phương thức duy nhất được API ghi chép, và không gửi đi nơi nào khác. Người duy trì Fontes đã đọc trang điều khoản của New York vào ngày 2026-12-02 và không thấy điều gì hạn chế việc sử dụng này.

Hãy đặt chúng làm biến môi trường cho máy chủ Fontes trong thiết lập MCP của ứng dụng. Các
trình cài đặt hỏi các khóa này sau khi cài đặt, và trình khởi chạy **Add or change keys** của chúng
dùng để thay đổi chúng về sau.

Ngoài ra, một số ít nguồn nêu trong điều khoản rằng việc truy cập tự động cần sự cho phép của bên công bố.
Các nguồn này được đánh dấu OFF và vẫn tắt. Khóa không thay đổi điều đó; chỉ sự cho phép của bên công bố
mới thay đổi được (khi đó hãy đặt `WLM_PERMITTED=<codes>`).

## Các phiên bản cũ và các quốc gia bổ sung đến từ đâu?

Ở 13 quốc gia, các phiên bản cũ đến từ bên công bố chính thức: Úc, Áo, Tây Ban Nha, Nhật Bản, Pháp, Hà Lan, Slovakia, Brazil, Vương quốc Anh, New Zealand, Costa Rica, Albania và Trinidad và Tobago. Hãy truyền `date` cho `get_legislation_provision`, `get_legislation_text` hoặc `get_legislation_toc`; câu trả lời nêu tên phiên bản và các ngày nó có hiệu lực. New Zealand cần khóa miễn phí của riêng bạn (xem KEYS.md). Albania và Trinidad và Tobago lưu các bản chụp (snapshot), nên một sửa đổi muộn hơn có thể bị thiếu. Ở mọi nơi khác, các phiên bản cũ đến từ Lexifina.

Từ [Lexifina](https://github.com/lexifina/global-law), đơn vị lưu giữ pháp luật của khoảng 200 quốc gia dưới dạng lịch sử git: mỗi thay đổi là một commit ghi ngày nó có hiệu lực. Fontes đọc dữ liệu này qua máy chủ miễn phí của Lexifina. Hai công cụ dùng nó: `get_law_on_date` (một điều khoản có hiệu lực vào một ngày, kể cả trong quá khứ, cùng đạo luật sửa đổi gần nhất) và `get_law_history` (mọi đạo luật đã sửa đổi một điều khoản, hoặc thay đổi từng từ giữa hai ngày). Fontes cũng đọc theo cách này 86 quốc gia và vùng lãnh thổ khác, chỉ cho văn bản pháp luật (ví dụ Ghana, Kenya, Sri Lanka, Kazakhstan, Nga, Hàn Quốc, Bỉ, Lithuania, Ukraine, Malaysia, Thái Lan và Ả Rập Xê Út). Chúng tách biệt với 130 phạm vi tài phán có phạm vi bao quát chính thức trực tiếp, và phạm vi bao quát của từng quốc gia khác nhau rất nhiều (hồ sơ quốc gia của Kenya có 9 đạo luật). Các đạo luật của Ấn Độ cũng đến từ hồ sơ của Lexifina, vì điều khoản của India Code cấm truy cập tự động; các phán quyết của Tòa án Tối cao Ấn Độ thì trực tiếp.

Lexifina không phải là bên công bố chính thức, và hồ sơ của họ không trực tiếp: Lexifina kiểm tra lại từng quốc gia theo thời gian. Mọi câu trả lời đều nêu Lexifina là nguồn, dẫn liên kết tới trang của bên công bố chính thức và cho biết hồ sơ bao quát đến đâu.

Lexifina cho rằng văn bản pháp luật chính thức không được bảo hộ bản quyền, nên ở một số quốc gia họ sao chép các trang mà điều khoản của chúng cấm Fontes sử dụng. Đối với mọi nội dung do chính Fontes tải về, Fontes giữ nguyên điều khoản bằng văn bản và giới hạn tần suất của từng nguồn; nội dung đi qua Lexifina tuân theo đánh giá pháp lý riêng của Lexifina, được ghi theo từng quốc gia trong kho mã của họ. Một số nguồn có hạn chế (nguồn của Kenya là CC BY-NC). Từ khóa tìm kiếm, trích dẫn và ngày tháng của bạn được gửi tới máy chủ của Lexifina đối với các trường hợp này. Đặt `WLM_LEXIFINA=0` để tắt. Máy chủ miễn phí cho phép 60 lượt gọi mỗi phút và 10.000 lượt mỗi ngày trên mỗi địa chỉ internet; không cần khóa hay tài khoản. Fontes không liên kết với Lexifina.

## Những gì rời khỏi máy tính của tôi?

Các tìm kiếm của bạn chỉ được gửi tới nguồn đang được tìm kiếm (với các công cụ và quốc gia của Lexifina, đó là máy chủ của Lexifina). Fontes không lưu giữ cơ sở dữ liệu và không cần
tài khoản.

Ngoài các nguồn, mỗi ngày một lần Fontes hỏi PyPI xem có phiên bản mới hơn không (tắt
bằng `FONTES_NO_UPDATE_CHECK=1`). Số liệu sử dụng tắt trừ khi bạn bật, và một báo cáo lỗi
chỉ được gửi sau khi bạn đã xem và xác nhận. Ứng dụng AI của bạn thấy cuộc trò chuyện của bạn theo
điều khoản riêng của ứng dụng đó.

Chi tiết đầy đủ: [PRIVACY.md](PRIVACY.md).

## Đây có phải là tư vấn pháp lý không?

Không. Fontes là công cụ nghiên cứu. Fontes tìm văn bản; Fontes không cho bạn biết ý nghĩa của văn bản đối với
vụ việc của bạn, và việc sử dụng Fontes không tạo ra quan hệ luật sư – khách hàng với bất kỳ ai. Ứng dụng AI có thể
đọc sai một văn bản, vì vậy hãy đọc toàn văn bản án hoặc điều khoản trước khi dựa vào. Để được tư vấn, hãy hỏi
một luật sư có đủ tư cách hành nghề tại nơi phát sinh câu hỏi của bạn.

## Ai duy trì Fontes? Fontes có tiếp tục hoạt động không?

Một người: Yüce Karapazar. Không có công ty nào đứng sau Fontes, không có hợp đồng hỗ trợ và không có
cam kết về mức độ dịch vụ. Không cung cấp dịch vụ pháp lý.

Các nguồn được kiểm tra mỗi ngày một lần và kết quả được công bố trên
[trang trạng thái](https://ykarapazar.github.io/fontes/status/). Trang web của tòa án và cơ quan nhà nước
thay đổi mà không báo trước, nên một nguồn có thể ngừng hoạt động bất cứ lúc nào. Không có bảo đảm nào rằng bất kỳ nguồn nào,
hay chính Fontes, sẽ tiếp tục hoạt động. Fontes được cung cấp "nguyên trạng", không có bảo đảm (mục 7
và 8 của [LICENSE](../../../LICENSE)).

## Một văn bản bị sai, lỗi thời hoặc một nguồn bị hỏng. Tôi báo cáo bằng cách nào?

- Mở một issue bằng biểu mẫu "Broken or wrong source":
  <https://github.com/ykarapazar/fontes/issues/new/choose>. Nêu rõ phạm vi tài phán nào, bạn đã
  hỏi gì, bạn nhận được gì, và trang chính thức thể hiện văn bản đúng.
- Hoặc đề nghị ứng dụng AI của bạn "báo cáo một lỗi của Fontes" (hoặc chạy `fontes report-bug`). Bạn xem báo cáo trước khi
  bất cứ thứ gì được gửi đi.
- Hoặc gửi email tới fontesmcp@proton.me.

Không đưa thông tin về khách hàng hoặc tình tiết bảo mật vào báo cáo.

**Nếu bạn vận hành một trong các nguồn** và có điều gì sai (điều khoản của bạn, robots.txt của bạn, giới hạn tần suất
của bạn), hãy gửi email tới fontesmcp@proton.me. Nguồn đó sẽ được sửa hoặc bị tắt.

## Fontes khác gì so với các công cụ nghiên cứu pháp lý trực tuyến (hosted)?

- **Fontes chạy trên máy tính của bạn.** Không có máy chủ Fontes và không có tài khoản. Điều đó cũng có nghĩa là Fontes
  chỉ hoạt động trong các ứng dụng có thể khởi chạy máy chủ MCP cục bộ (Claude Desktop, ứng dụng ChatGPT trên máy tính, Codex, Cursor, VS Code
  và tương tự), không hoạt động trong các ứng dụng chỉ chạy trên web vốn chỉ chấp nhận connector được lưu trữ trên máy chủ.
- **Fontes không có cơ sở dữ liệu.** Mỗi lượt tìm kiếm được gửi trực tiếp tới chính trang web hoặc API của bên công bố, nên
  kết quả cập nhật đúng như nguồn, và chất lượng tìm kiếm là chất lượng của chính nguồn đó. Không có tìm kiếm
  ngữ nghĩa trên một chỉ mục được tuyển chọn.
- **Fontes không đặt giới hạn sử dụng.** Fontes không có giới hạn số lượt gọi hằng tháng. Fontes giãn cách các yêu cầu tới từng
  trang web, và một số nguồn giới hạn tốc độ hoặc tần suất truy vấn.
- **Fontes là mã nguồn mở.** Bạn có thể đọc mọi adapter và thấy chính xác mỗi văn bản đến từ đâu.
- **Không có nhà cung cấp nào đứng sau.** Không có hợp đồng, bộ phận hỗ trợ hay cam kết thời gian hoạt động (xem "Ai
  duy trì Fontes?").

## Fontes hoạt động với những ứng dụng và hệ thống nào?

Mọi ứng dụng MCP có thể chạy máy chủ cục bộ (stdio), ví dụ Claude Desktop, Claude Code,
Codex, Cursor, VS Code (GitHub Copilot), Gemini CLI, Windsurf, Zed, LM Studio và Cline. Fontes
chạy trên macOS, Windows và Linux, ở bất kỳ đâu uv chạy được (Python 3.13+). Trên máy Mac hoặc PC Windows, một trình cài đặt một lần nhấp thiết lập
Claude Desktop, Codex (và ứng dụng ChatGPT trên máy tính), Claude Code, Cursor, VS Code, Windsurf, Gemini CLI, Zed, LM Studio và
Cline trong một lần. Các bước cho từng ứng dụng: [INSTALL.md](INSTALL.md).

## Tôi có thể đóng góp mã không?

Hiện tại thì không. Các issue, báo cáo về nguồn và đề xuất phạm vi tài phán đều được hoan nghênh. Xem
[CONTRIBUTING.md](../../../CONTRIBUTING.md).
