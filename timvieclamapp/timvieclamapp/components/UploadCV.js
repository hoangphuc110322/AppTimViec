import React, { useState } from "react";
import { View, Text, StyleSheet, TouchableOpacity, Alert } from "react-native";
import * as DocumentPicker from "expo-document-picker";
import Icon from "react-native-vector-icons/MaterialCommunityIcons";
import { authApis, endpoints } from "../configs/Apis";
import { getToken } from "../utils/Utils";

const UploadCV = ({ navigation }) => {
  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);

  // Hàm chọn file
  const pickDocument = async () => {
    try {
      const res = await DocumentPicker.getDocumentAsync({
        type: [
          "application/pdf",
          "application/msword",
          "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        ],
        copyToCacheDirectory: true,
      });

      if (res.canceled) {
        // Người dùng hủy chọn file
        return;
      }

      if (res.assets && res.assets.length > 0) {
        const pickedFile = res.assets[0];

        if (pickedFile.size && pickedFile.size > 5 * 1024 * 1024) {
          Alert.alert("Lỗi", "File không được vượt quá 5MB.");
          return;
        }

        setFile(pickedFile);
      }
    } catch (err) {
      Alert.alert("Lỗi", "Không thể chọn file.");
    }
  };

  // Xóa file đã chọn
  const removeFile = () => {
    setFile(null);
  };

  // Hàm xử lý tải CV lên
  const uploadCV = async () => {
    if (!file) {
      Alert.alert("Thông báo", "Vui lòng chọn file CV trước.");
      return;
    }

    try {
      setUploading(true);

      // Chuẩn bị dữ liệu để upload
      const formData = new FormData();

      formData.append("ten", file.name);
      formData.append("cv", {
        uri: file.uri,
        name: file.name,
        type: `${file.mimeType?.split("/")[0] || "application"}/${file.name
          .split(".")
          .pop()}`,
      });

      // Gửi dữ liệu tới API
      const token = await getToken();
      await authApis(token).post(endpoints["cv"], formData, {
        headers: {
          "Content-Type": "multipart/form-data",
        },
      });

      Alert.alert("Thành công", `Đã tải lên file: ${file.name}`);

      navigation.goBack()
    } catch (error) {
      console.error("Upload error:", error);
      Alert.alert("Lỗi", "Tải lên thất bại. Vui lòng thử lại.");
    } finally {
      setUploading(false);
    }
  };

  return (
    <View style={styles.container}>
      <TouchableOpacity
        style={[styles.uploadBox, file && styles.uploadBoxSelected]}
        onPress={pickDocument}
        activeOpacity={0.7}
      >
        {file ? (
          <View style={styles.fileInfo}>
            <Icon name="file-document" size={24} color="#2e7d32" />
            <View style={{ flex: 1, marginLeft: 10 }}>
              <Text numberOfLines={1} style={styles.fileName}>
                {file.name}
              </Text>
              <Text style={styles.fileSize}>
                {file.size ? (file.size / 1024).toFixed(0) : "?"} KB
              </Text>
            </View>
            <TouchableOpacity
              onPress={removeFile}
              hitSlop={{ top: 10, bottom: 10, left: 10, right: 10 }}
            >
              <Icon name="close-circle" size={24} color="#888" />
            </TouchableOpacity>
          </View>
        ) : (
          <>
            <Icon name="cloud-upload-outline" size={40} color="#4caf50" />
            <Text style={styles.uploadText}>Nhấn để tải lên</Text>
            <Text style={styles.uploadDesc}>
              Hỗ trợ định dạng .doc, .docx, pdf có kích thước dưới{" "}
              <Text style={{ fontWeight: "700" }}>5MB</Text>
            </Text>
          </>
        )}
      </TouchableOpacity>

      <View style={styles.uploadContainer}>
        <TouchableOpacity
          style={styles.button}
          onPress={uploadCV}
          disabled={uploading}
        >
          <Text style={styles.buttonText}>
            {uploading ? "Đang tải CV" : "Tải CV lên"}
          </Text>
        </TouchableOpacity>
      </View>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: "#f9fefa",
    paddingHorizontal: 20,
    paddingTop: 10,
  },
  uploadBox: {
    height: 160,
    borderRadius: 8,
    borderWidth: 2,
    borderStyle: "dashed",
    borderColor: "#b0b0b0",
    backgroundColor: "#fff",
    justifyContent: "center",
    alignItems: "center",
    padding: 15,
  },
  uploadBoxSelected: {
    borderColor: "#4caf50",
  },
  uploadText: {
    fontSize: 18,
    fontWeight: "600",
    marginTop: 8,
    color: "#4caf50",
  },
  uploadDesc: {
    fontSize: 14,
    marginTop: 5,
    color: "#666",
    textAlign: "center",
  },
  fileInfo: {
    backgroundColor: "#f3f4f5",
    flexDirection: "row",
    alignItems: "center",
    width: "100%",
    borderRadius: 10,
    padding: 10,
  },
  fileName: {
    fontSize: 16,
    fontWeight: "600",
    color: "#2e7d32",
  },
  fileSize: {
    fontSize: 12,
    color: "#4caf50",
  },
  uploadContainer: {
    position: "absolute",
    left: 0,
    right: 0,
    bottom: 0,
  },
  button: {
    margin: 10,
    backgroundColor: "#4caf50",
    borderRadius: 8,
    paddingVertical: 14,
    alignItems: "center",
  },
  buttonText: {
    color: "#fff",
    fontSize: 18,
    fontWeight: "600",
  },
});

export default UploadCV;
