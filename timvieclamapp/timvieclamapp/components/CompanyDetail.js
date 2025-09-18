import {
  View,
  Text,
  ScrollView,
  Image,
  Linking,
  TouchableOpacity,
  Dimensions,
} from "react-native";
import { Button } from "react-native-paper";
import { TabView, SceneMap, TabBar } from "react-native-tab-view";
import { useContext, useEffect, useState } from "react";
import Ionicons from "react-native-vector-icons/Ionicons";
import Apis, { authApis, endpoints } from "../configs/Apis";
import { getToken } from "../utils/Utils";
import { MyUserContext } from "../configs/MyContexts";

const CompanyDetail = ({ route }) => {
  const companyId = route.params?.companyId;
  const [company, setCompany] = useState({});
  const [index, setIndex] = useState(0);
  const user = useContext(MyUserContext);
  const [routes] = useState([
    { key: "info", title: "Giới thiệu công ty" },
    { key: "jobs", title: `Tin tuyển dụng (${company.so_viec_lam})` },
  ]);

  const loadCompDetails = async () => {
    let res = null;
    if (user) {
      const token = await getToken();
      res = await authApis(token).get(endpoints["cong-ty-chi-tiet"](companyId));
    } else {
      res = await Apis.get(endpoints["cong-ty-chi-tiet"](companyId));
    }
    setCompany(res.data);
  };

  const InfoRoute = () => (
    <ScrollView style={{ padding: 16 }}>
      <Text style={{ fontWeight: "bold", fontSize: 16, marginBottom: 8 }}>
        Giới thiệu công ty
      </Text>
      <Text style={{ fontSize: 14, color: "#333", lineHeight: 22 }}>
        {company.description}
      </Text>
    </ScrollView>
  );

  const JobsRoute = () => (
    <View style={{ padding: 16 }}>
      <Text>(Danh sách tin tuyển dụng tại đây...)</Text>
    </View>
  );

  const renderScene = SceneMap({
    info: InfoRoute,
    jobs: JobsRoute,
  });

  useEffect(() => {
    loadCompDetails();
  }, [companyId]);

  console.info("Com=ng ty", company);

  return (
    <ScrollView style={{ flex: 1, backgroundColor: "#fff" }}>
      <Image
        source={{ uri: company.anh_nen }}
        style={{ width: "100%", height: 150 }}
        resizeMode="cover"
      />
      <View style={{ alignItems: "center", marginTop: -40 }}>
        <Image
          source={{ uri: company.anh_logo }}
          style={{
            width: 80,
            height: 80,
            borderRadius: 16,
            backgroundColor: "#fff",
          }}
        />
      </View>

      <View style={{ alignItems: "center", marginVertical: 8 }}>
        <Text style={{ fontSize: 16, fontWeight: "bold", textAlign: "center" }}>
          {company.ten_cong_ty}
        </Text>
      </View>

      <View
        style={{
          flexDirection: "row",
          justifyContent: "center",
          gap: 20,
          marginVertical: 4,
        }}
      >
        <View style={{ flexDirection: "row", alignItems: "center", gap: 7 }}>
          <Ionicons name="people" size={16} color="#666" />
          <Text>0 người theo dõi</Text>
        </View>

        <View style={{ flexDirection: "row", alignItems: "center", gap: 7 }}>
          <Ionicons name="business" size={16} color="#666" />
          <Text>{company.quy_mo?.quy_mo}</Text>
        </View>
      </View>

      <Button
        mode="outlined"
        icon="plus"
        textColor="#fff"
        onPress={() => console.log("Theo dõi")}
        labelStyle={{ fontWeight: "bold", fontSize: 16 }}
        style={{
          marginHorizontal: 16,
          marginBlock: 20,
          borderRadius: 10,
          backgroundColor: "#00b14f",
          paddingVertical: 4,
          borderWidth: 0,
        }}
        contentStyle={{ flexDirection: "row-reverse" }}
      >
        Theo dõi công ty
      </Button>

      <TabView
        navigationState={{ index, routes }}
        renderScene={renderScene}
        onIndexChange={setIndex}
        initialLayout={{ width: Dimensions.get("window").width }}
        renderTabBar={(props) => (
          <TabBar
            {...props}
            scrollEnabled
            indicatorStyle={{ backgroundColor: "#00b14f" }}
            style={{ backgroundColor: "#fff" }}
            activeColor="#00b14f"
            inactiveColor="#888"
            labelStyle={{ fontWeight: "bold", fontSize: 14 }}
          />
        )}
      />
    </ScrollView>
  );
};

export default CompanyDetail;
