import { useNavigation } from "@react-navigation/native";
import { Image, Text, TouchableOpacity, View } from "react-native";
import { Button } from "react-native-paper";
import Ionicons from "react-native-vector-icons/Ionicons";

const CompanyCard = ({ company }) => {
  const navigation = useNavigation();

  return (
    <TouchableOpacity
      style={{
        flexDirection: "row",
        borderWidth: 1,
        borderColor: "#ddd",
        padding: 10,
        borderRadius: 10,
        backgroundColor: "#fff",
        marginBottom: 12,
        marginHorizontal: 8,
      }}
      onPress={() => navigation.navigate("CompanyDetail", { companyId: company.id })}
    >
      <Image
        source={{ uri: company.anh_logo }}
        style={{ width: 50, height: 50, borderRadius: 10, marginRight: 12 }}
      />

      <View style={{ flex: 1 }}>
        <Text style={{ fontWeight: "bold", fontSize: 16 }}>
          {company.ten_cong_ty}
        </Text>
        {/* <Text style={{ color: "#555", marginTop: 2 }}>{company.category}</Text> */}
        <View
          style={{
            marginTop: 6,
            backgroundColor: "#f0f0f0",
            alignSelf: "flex-start",
            paddingHorizontal: 8,
            paddingVertical: 2,
            borderRadius: 4,
          }}
        >
          <Text style={{ fontSize: 12, color: "#333" }}>
            {company.so_viec_lam} việc làm
          </Text>
        </View>

        <Button
          mode="outlined"
          icon={({ size, color }) => (
            <Ionicons name="add" size={20} color="#00aa00" />
          )}
          textColor="#00aa00"
          contentStyle={{
            paddingVertical: 0,
          }}
          style={{
            borderColor: "#00aa00",
            borderWidth: 1,
            borderRadius: 50,
            marginTop: 20,
            marginBottom: 10,
          }}
          labelStyle={{
            fontWeight: "bold",
            fontSize: 14,
            marginLeft: 20,
          }}
          onPress={() => console.log("Theo dõi")}
        >
          Theo dõi
        </Button>
      </View>
    </TouchableOpacity>
  );
};

export default CompanyCard;
