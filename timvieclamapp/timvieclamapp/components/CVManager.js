import React, { useContext, useEffect, useState } from "react";
import {
  View,
  Text,
  TouchableOpacity,
  FlatList,
  StyleSheet,
  Alert,
} from "react-native";
import * as DocumentPicker from "expo-document-picker";
import Ionicons from "react-native-vector-icons/Ionicons";
import { MyUserContext } from "../configs/MyContexts";
import { SafeAreaView } from "react-native-safe-area-context";
import { authApis, endpoints } from "../configs/Apis";
import { formatDateDMY, getToken } from "../utils/Utils";
import { useIsFocused, useNavigation } from "@react-navigation/native";

export default function CVManager() {
  const [cvList, setCvList] = useState([]);
  const user = useContext(MyUserContext);
  const navigation = useNavigation();
  const isFocused = useIsFocused();

  const loadCV = async () => {
    try {
      const token = await getToken();
      const res = await authApis(token).get(endpoints["cv"]);

      setCvList(res.data);
    } catch (err) {
      console.error("Load CV error:", err.message);
    }
  };

  const pickDocument = () => {
    if (!user) {
      navigation.navigate("login");
      return;
    }

    navigation.navigate("upcv");
  };

  const deleteCV = async (cvId) => {
    Alert.alert(
      "Xác nhận",
      "Bạn có chắc muốn xóa CV này?",
      [
        { text: "Hủy", style: "cancel" },
        {
          text: "Xóa",
          style: "destructive",
          onPress: async () => {
            try {
              const token = await getToken();
              await authApis(token).delete(endpoints["xoa-cv"](cvId));
              loadCV();
            } catch (err) {
              console.error("Xóa CV thất bại:", err.message);
              Alert.alert("Lỗi", "Không thể xóa CV. Vui lòng thử lại.");
            }
          },
        },
      ],
      { cancelable: true }
    );
  };

  useEffect(() => {
    if (user) loadCV();
  }, [isFocused]);

  const renderItem = ({ item }) => (
    <View style={styles.cvItem}>
      <View style={styles.cvImagePlaceholder}>
        <Ionicons name="document-outline" size={48} color="#ccc" />
      </View>
      <View style={{ flex: 1 }}>
        <Text style={styles.cvName} numberOfLines={1}>
          {item.ten}
        </Text>
        <Text style={styles.cvDate}>{formatDateDMY(item.ngay_tao)}</Text>
      </View>
      <TouchableOpacity
        onPress={() => deleteCV(item.id)}
        style={styles.deleteButton}
      >
        <Ionicons name="trash-outline" size={24} color="#e53935" />
      </TouchableOpacity>
    </View>
  );

  return (
    <SafeAreaView style={{ flex: 1 }}>
      <View style={styles.container}>
        <Text style={styles.title}>Quản lý CV</Text>
        <Text style={styles.subTitle}>CV đã tạo trên TopCV</Text>
        {user ? (
          <FlatList
            data={cvList}
            keyExtractor={(item) => item.id.toString()}
            renderItem={renderItem}
            contentContainerStyle={{ paddingBottom: 100 }}
          />
        ) : (
          <Text>Vui lòng đăng nhập để xem CV của bạn.</Text>
        )}
        <TouchableOpacity style={styles.addButton} onPress={pickDocument}>
          <Ionicons name="add" size={32} color="white" />
        </TouchableOpacity>
      </View>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: "#fff", padding: 16 },
  title: {
    fontSize: 18,
    fontWeight: "600",
    textAlign: "center",
    marginBottom: 12,
  },
  subTitle: { fontSize: 16, fontWeight: "600", marginVertical: 8 },
  cvItem: {
    backgroundColor: "#f9f9f9",
    borderRadius: 8,
    padding: 12,
    marginBottom: 12,
    width: "100%",
  },
  cvImagePlaceholder: {
    backgroundColor: "#dde1e6",
    borderRadius: 8,
    width: 120,
    height: 160,
    justifyContent: "center",
    alignItems: "center",
    position: "relative",
    marginBottom: 8,
  },
  cvName: { fontWeight: "600", fontSize: 15, marginBottom: 4 },
  cvDate: { fontSize: 12, color: "#999" },
  addButton: {
    position: "absolute",
    right: 20,
    bottom: 20,
    backgroundColor: "#4faf5c",
    width: 56,
    height: 56,
    borderRadius: 28,
    justifyContent: "center",
    alignItems: "center",
    elevation: 4,
  },
  deleteButton: {
    position: "absolute",
    right: 0,
    padding: 20,
  },
});
