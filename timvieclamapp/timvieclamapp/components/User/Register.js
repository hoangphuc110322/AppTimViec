import { Image, ScrollView, TouchableOpacity, View } from "react-native";
import {
  Button,
  HelperText,
  Text,
  TextInput,
  RadioButton,
  Card,
} from "react-native-paper";
import MyStyles from "../../styles/MyStyles";
import { useState } from "react";
import * as ImagePicker from "expo-image-picker";
import Apis, { endpoints } from "../../configs/Apis";
import { useNavigation } from "@react-navigation/native";
import { SafeAreaView } from "react-native-safe-area-context";

const Register = () => {
  const info = [
    {
      label: "Tên",
      field: "first_name",
      secureTextEntry: false,
      icon: "account",
    },
    {
      label: "Họ và tên lót",
      field: "last_name",
      secureTextEntry: false,
      icon: "account",
    },
    {
      label: "Email",
      field: "email",
      secureTextEntry: false,
      icon: "email",
    },
    {
      label: "Mật khẩu",
      field: "password",
      secureTextEntry: true,
      icon: "lock",
    },
    {
      label: "Xác nhận mật khẩu",
      field: "confirm",
      secureTextEntry: true,
      icon: "lock-check",
    },
  ];

  const [user, setUser] = useState({ role: "candidate" });
  const [msg, setMsg] = useState(null);
  const [loading, setLoading] = useState(false);
  const nav = useNavigation();

  const setState = (value, field) => {
    setUser({ ...user, [field]: value });
  };

  const pick = async () => {
    let { status } = await ImagePicker.requestMediaLibraryPermissionsAsync();
    if (status !== "granted") {
      alert("Không có quyền truy cập thư viện ảnh!");
    } else {
      const result = await ImagePicker.launchImageLibraryAsync({
        mediaTypes: ImagePicker.MediaTypeOptions.Images,
      });

      if (!result.canceled && result.assets.length > 0) {
        setState(result.assets[0], "avatar");
      }
    }
  };

  const validate = () => {
    for (let i of info) {
      if (!(i.field in user) || user[i.field] === "") {
        setMsg(`Vui lòng nhập ${i.label}!`);
        return false;
      }
    }

    if (user.password !== user.confirm) {
      setMsg("Mật khẩu xác nhận không khớp!");
      return false;
    }

    if (!user.role) {
      setMsg("Vui lòng chọn vai trò!");
      return false;
    }

    return true;
  };

  const register = async () => {
    if (validate()) {
      try {
        setLoading(true);
        let form = new FormData();
        for (let key in user) {
          if (key === "confirm") continue;

          if (key === "avatar") {
            form.append(key, {
              uri: user.avatar.uri,
              name: user.avatar.fileName,
              type: `${user.avatar.type}/${user.avatar.fileName.split(".").pop()}`,
            });
          } else {
            form.append(key, user[key]);
          }
        }

        await Apis.post(endpoints["register"], form, {
          headers: {
            "Content-Type": "multipart/form-data",
          },
        });

        nav.navigate("login");
      } catch (ex) {
        console.error(ex);
        setMsg("Đăng ký thất bại!");
      } finally {
        setLoading(false);
      }
    }
  };

  return (
    <SafeAreaView>
      <ScrollView
        contentContainerStyle={{
          flexGrow: 1,
          justifyContent: "center",
          padding: 20,
        }}
      >
        <Card style={{ padding: 20, borderRadius: 16, elevation: 4 }}>
          <Text
            variant="titleLarge"
            style={{ textAlign: "center", marginBottom: 20 }}
          >
            Đăng ký tài khoản
          </Text>

          <HelperText type="error" visible={msg != null}>
            {msg}
          </HelperText>

          {info.map((i) => (
            <TextInput
              key={i.field}
              label={i.label}
              value={user[i.field]}
              onChangeText={(t) => setState(t, i.field)}
              secureTextEntry={i.secureTextEntry}
              style={MyStyles.m}
              mode="outlined"
              right={<TextInput.Icon icon={i.icon} />}
            />
          ))}

          <TouchableOpacity
            style={[MyStyles.m, { alignItems: "center" }]}
            onPress={pick}
          >
            <Text style={{ textDecorationLine: "underline", color: "#1e90ff" }}>
              Chọn ảnh đại diện...
            </Text>
          </TouchableOpacity>

          {user.avatar && (
            <Image
              source={{ uri: user.avatar.uri }}
              style={[MyStyles.avatar, { alignSelf: "center" }]}
            />
          )}

          <View style={MyStyles.m}>
            <Text style={{ marginBottom: 5 }}>Chọn vai trò:</Text>
            <RadioButton.Group
              onValueChange={(value) => setState(value, "role")}
              value={user.role}
            >
              <View style={{ flexDirection: "row", alignItems: "center" }}>
                <RadioButton value="UNGVIEN" />
                <Text>Ứng Viên</Text>
                <RadioButton value="NHATUYENDUNG" style={{ marginLeft: 20 }} />
                <Text>Nhà Tuyển Dụng</Text>
              </View>
            </RadioButton.Group>
          </View>

          <Button
            mode="contained"
            onPress={register}
            disabled={loading}
            loading={loading}
            style={{ marginTop: 10 }}
          >
            Đăng ký
          </Button>

          <View
            style={{
              marginTop: 15,
              flexDirection: "row",
              justifyContent: "center",
            }}
          >
            <Text>Bạn đã có tài khoản? </Text>
            <TouchableOpacity onPress={() => nav.navigate("login")}>
              <Text style={{ color: "#1e90ff", fontWeight: "bold" }}>
                Đăng nhập
              </Text>
            </TouchableOpacity>
          </View>
        </Card>
      </ScrollView>
    </SafeAreaView>
  );
};

export default Register;
