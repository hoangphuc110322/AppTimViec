import { Image, ScrollView, TouchableOpacity, View } from "react-native";
import { Button, HelperText, Text, TextInput } from "react-native-paper";
import MyStyles from "../../styles/MyStyles";
import { useContext, useState } from "react";
import * as ImagePicker from "expo-image-picker";
import Apis, { authApis, endpoints } from "../../configs/Apis";
import { useNavigation } from "@react-navigation/native";
import AsyncStorage from "@react-native-async-storage/async-storage";
import { MyDispatchContext } from "../../configs/MyContexts";

const Login = () => {
  const info = [
    { label: "Email", field: "username", secureTextEntry: false, icon: "email" },
    {
      label: "Mật khẩu",
      field: "password",
      secureTextEntry: true,
      icon: "eye",
    },
  ];

  const [user, setUser] = useState({});
  const [msg, setMsg] = useState(null);
  const [loading, setLoading] = useState(false);
  const nav = useNavigation();
  const dispatch = useContext(MyDispatchContext);

  const setState = (value, field) => {
    setUser({ ...user, [field]: value });
  };

  const validate = () => {
    for (let i of info) {
      if (!(i.field in user) || user[i.field] === "") {
        setMsg(`Vui lòng nhập ${i.label}!`);
        return false;
      }
    }
    return true;
  };

  const login = async () => {
    if (validate() === true) {
      setLoading(true);
      try {
        let res = await Apis.post(endpoints["login"], {
          ...user,
          client_id: "txM2QWgfkGa2RbIeXC4QD6EsVWEBqQ6g64SLOjQP",
          client_secret:
            "ZCutw43nen9HXFfdzmnrimh3gT3kcDnoxH0fo2EQZqdDbAKYKpe8ggMStImptJqZ7EbWAjH7ClDzQlRRfv5i6tqnNS41l4ePfoUZJYJzAH7hDprVOwNZnO3cYVFKonZi",
          grant_type: "password",
        });
        await AsyncStorage.setItem("token", res.data.access_token);

        let u = await authApis(res.data.access_token).get(
          endpoints["current-user"]
        );

        dispatch({ type: "login", payload: u.data });

        nav.navigate("trang-chu");
      } catch (ex) {
        console.error(ex);
        setMsg("Sai thông tin đăng nhập hoặc lỗi hệ thống.");
      } finally {
        setLoading(false);
      }
    }
  };

  return (
    <ScrollView
      contentContainerStyle={{
        flexGrow: 1,
        justifyContent: "center",
        padding: 24,
      }}
    >
      <View style={{ alignItems: "center", marginBottom: 32 }}>
        <Text variant="headlineMedium" style={{ fontWeight: "bold" }}>
          Đăng nhập
        </Text>
      </View>

      <HelperText type="error" visible={msg !== null}>
        {msg}
      </HelperText>

      {info.map((i) => (
        <TextInput
          key={i.field}
          label={i.label}
          value={user[i.field]}
          onChangeText={(t) => setState(t, i.field)}
          secureTextEntry={i.secureTextEntry}
          style={{ marginBottom: 16 }}
          mode="outlined"
          right={<TextInput.Icon icon={i.icon} />}
        />
      ))}

      <Button
        onPress={login}
        disabled={loading}
        loading={loading}
        mode="contained"
        style={{ marginBottom: 24, paddingVertical: 6 }}
      >
        Đăng nhập
      </Button>

      <View style={{ alignItems: "center", marginBottom: 16 }}>
        <Text>
          Chưa có tài khoản?{" "}
          <Text
            style={{ color: "#007bff", fontWeight: "bold" }}
            onPress={() => nav.navigate("register")}
          >
            Đăng ký ngay
          </Text>
        </Text>
      </View>

      <View style={{ alignItems: "center" }}>
        <TouchableOpacity onPress={() => nav.navigate("trang-chu")}>
          <Text
            style={{
              color: "#007bff",
              fontWeight: "bold",
              textDecorationLine: "underline",
            }}
          >
            Trải nghiệm không cần đăng nhập
          </Text>
        </TouchableOpacity>
      </View>
    </ScrollView>
  );
};

export default Login;
