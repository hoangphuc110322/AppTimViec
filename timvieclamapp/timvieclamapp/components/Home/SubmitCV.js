import React, { useContext, useEffect, useState } from "react";
import {
  View,
  Text,
  TextInput,
  StyleSheet,
  TouchableOpacity,
  Alert,
} from "react-native";
import { Picker } from "@react-native-picker/picker";
import { SafeAreaView } from "react-native-safe-area-context";
import { MyUserContext } from "../../configs/MyContexts";
import { authApis, endpoints } from "../../configs/Apis";
import { getToken } from "../../utils/Utils";

export default function SubmitCV({ navigation, route }) {
  const user = useContext(MyUserContext);
  const [cvList, setCvList] = useState([]);
  const [selectedCV, setSelectedCV] = useState(null);
  const [introduction, setIntroduction] = useState("");
  const [loading, setLoading] = useState(false);

  const loadCV = async () => {
    try {
      const token = await getToken();
      let res = await authApis(token).get(endpoints["cv"]);
      setCvList(res.data);
      if (res.data.length > 0) setSelectedCV(res.data[0].id);
    } catch (error) {
      console.error("Lỗi tải CV:", error);
    }
  };

  useEffect(() => {
    if (user) loadCV();
  }, []);

  const submit = async () => {
    if (!selectedCV || introduction.trim() === "") {
      Alert.alert("Lỗi", "Vui lòng chọn CV và nhập lời giới thiệu.");
      return;
    }

    try {
      setLoading(true);

      let formData = new FormData();
      formData.append("cv_id", selectedCV.toString());
      formData.append("gioi_thieu", introduction);

      const jobId = route?.params?.jobId;
      const token = await getToken();
      await authApis(token).post(endpoints["nop-cv"](jobId), formData, {
        headers: {
          "Content-Type": "multipart/form-data",
        },
      });

      Alert.alert("Thành công", "Ứng tuyển thành công!");
      navigation.goBack();
    } catch (err) {
      console.error("Apply error:", err);
      Alert.alert("Lỗi", "Ứng tuyển thất bại. Vui lòng thử lại.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <SafeAreaView style={styles.safeArea}>
      <View style={styles.container}>
        <Text style={styles.title}>Chọn CV của bạn</Text>
        <View style={styles.pickerContainer}>
          <Picker
            selectedValue={selectedCV}
            onValueChange={(itemValue) => setSelectedCV(itemValue)}
            style={styles.picker}
            dropdownIconColor="#4caf50"
          >
            {cvList.map((cv) => (
              <Picker.Item label={cv.ten} value={cv.id} key={cv.id} />
            ))}
          </Picker>
        </View>

        <Text style={styles.title}>Lời giới thiệu</Text>
        <TextInput
          style={styles.textArea}
          multiline
          numberOfLines={6}
          placeholder="Nhập lời giới thiệu của bạn tại đây..."
          value={introduction}
          onChangeText={setIntroduction}
        />
      </View>

      <View style={styles.submitContainer}>
        <TouchableOpacity
          style={styles.submitButton}
          onPress={submit}
          disabled={loading}
        >
          <Text style={styles.submitButtonText}>
            {loading ? "Đang xử lí..." : "Ứng tuyển"}
          </Text>
        </TouchableOpacity>
      </View>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  safeArea: {
    flex: 1,
    backgroundColor: "#f4fef7",
  },
  container: {
    flex: 1,
    padding: 20,
  },
  title: {
    fontSize: 16,
    fontWeight: "600",
    marginBottom: 8,
    color: "#2e7d32",
  },
  pickerContainer: {
    borderWidth: 1,
    borderColor: "#b0d6b1",
    borderRadius: 8,
    backgroundColor: "#fff",
    marginBottom: 20,
  },
  picker: {
    height: 50,
    width: "100%",
  },
  textArea: {
    borderWidth: 1,
    borderColor: "#b0d6b1",
    backgroundColor: "#fff",
    borderRadius: 8,
    padding: 12,
    textAlignVertical: "top",
    fontSize: 15,
    marginBottom: 30,
  },
  submitButton: {
    backgroundColor: "#4caf50",
    paddingVertical: 14,
    borderRadius: 8,
    alignItems: "center",
  },
  submitContainer: {
    position: "absolute",
    left: 0,
    right: 0,
    bottom: 0,
    margin: 15,
  },
  submitButtonText: {
    color: "#fff",
    fontSize: 18,
    fontWeight: "600",
  },
});
