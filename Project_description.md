# Project_AI dự đoán nghề nghiệp

<aside>
👉

**Input là 25 feature:** điểm học tập, sở thích, kỹ năng, tính cách, hoạt động ngoại khóa, định hướng ngành, hoàn cảnh học tập… 

**Output** là một trong các nhóm ngành nghề Kĩ thuật công nghệ, Nghệ thuật, Nghiệp vụ, Xã hội ( tôi muốn sau khi có đầu ra này sẽ có llm dự trên các điểm số và dự đoán output để đưa ra các nhóm ngành nghề cụ thể phù hợp với người khảo sát  phù hợp cũng như các kỹ năng, cách học cần phát triển đề phù hợp )

</aside>

<aside>
👉

**Lưu ý khi trước và sau khi train model:**

1. format đúng tên cột, đúng thứ tự cột khi train và khi infer 👉 Nếu sai thứ tự → model sai
2. Bạn phải build pipeline kiểu này:
    
    ```
    fromsklearn.pipelineimportPipeline
    
    pipeline=Pipeline([
        ("imputer", ...),
        ("encoder", ...),
        ("scaler", ...),
        ("model",XGBClassifier())
    ])
    👉 Sau đó:
    pipeline.fit(X_train,y_train)
    👉 Và deploy:
    pipeline.predict(X_input)   
    
    **joblib.dump(pipeline, "pipeline.pkl")**
    ```
    
    🔥 Lợi ích: Train & inference giống 100%, Không bao giờ lệch preprocessing
    
3. Lưu Data versioning (dataset_v1.csv - version, thời gian, số lượng data)
4. Lưu Model versioning ( model_v1.pkl - accuracy, feature list, trainning config)
5. Auto training flow (pipeline hệ thống)
    
    ```python
    1. Thu thập data
    2. Validate data
    3. Preprocess
    4. Train model
    5. Evaluate
    6. Save pipeline (model + preprocess)
    7. Deploy
    ```
    

Tổng kết:

<aside>
👉

**💡 7. Checklist cho bạn (rất quan trọng)**

Trước khi train:

- [ ]  Schema cố định
- [ ]  Mapping rõ ràng
- [ ]  Pipeline preprocessing

Sau khi train:

- [ ]  Lưu full pipeline
- [ ]  Lưu feature order
- [ ]  Lưu label mapping
- [ ]  Version model

Khi deploy:

- [ ]  Input validation
- [ ]  Handle unknown data
- [ ]  Monitor drift
</aside>

</aside>

<aside>
👉

## B. Lớp machine learning

Bạn đã có model XGB, nhưng hệ thống production cần thêm:

- **file model**
- **file preprocessing pipeline**
- **label encoder cho nghề nghiệp**
- **metadata**
    - version model
    - ngày train
    - dữ liệu train nào
    - metric nào là metric chính
- **ngưỡng tin cậy**
    - khi confidence thấp thì không đưa kết luận quá mạnh
- **giải thích dự đoán**
    - feature nào ảnh hưởng nhiều nhất
    - tại sao ra nghề A thay vì nghề B

</aside>

<aside>
👉

### API cho người dùng

- `POST /predict`
    - nhận dữ liệu người dùng
    - trả top nghề + xác suất + giải thích
- `POST /recommend`
    - nhận dữ liệu từ người dùng và kết quả dự đoán của  /predict
    - sử dụng llm trả gợi ý học kỹ năng / môn học / lộ trình

sử dụng fash API

</aside>

<aside>
👉

## D. Frontend

Tối thiểu cần 2 giao diện:

### 1. Giao diện người dùng

- điền khảo sát nghề nghiệp
- xem top nghề phù hợp
- xem giải thích
- xem biểu đồ xác suất
- xem lộ trình gợi ý

Công nghệ có thể dùng: html, css hoặc frame work đơn giản cho front end **React / Next.js** cho web

</aside>