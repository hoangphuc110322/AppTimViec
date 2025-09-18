import { useContext } from "react";
import { Text, View, StyleSheet } from "react-native";
import { MyDispatchContext, MyUserContext } from "../../configs/MyContexts";
import { Button } from "react-native-paper";
import { useNavigation } from "@react-navigation/native";
import AsyncStorage from "@react-native-async-storage/async-storage";

const Profile = () => {
  const user = useContext(MyUserContext);
  const dispatch = useContext(MyDispatchContext);
  const nav = useNavigation();

  const logout = async () => {
    await AsyncStorage.removeItem("token");
    dispatch({ type: "logout" });
    nav.reset({
      index: 0,
      routes: [{ name: "trang-chu" }],
    });
  };

  const login = () => {
    nav.navigate("login");
  };

  return (
    <View style={styles.container}>
      {user ? (
        <>
          <Text style={styles.greeting}>
            👋 Chào {user.first_name} {user.last_name}!
          </Text>
          <Button
            mode="contained"
            onPress={logout}
            style={styles.button}
            labelStyle={styles.buttonText}
          >
            Đăng xuất
          </Button>
        </>
      ) : (
        <>
          <Text style={styles.greeting}>Bạn chưa đăng nhập</Text>
          <Button
            mode="contained"
            onPress={login}
            style={styles.button}
            labelStyle={styles.buttonText}
          >
            Đăng nhập
          </Button>
        </>
      )}
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    justifyContent: "center", // căn giữa dọc
    alignItems: "center", // căn giữa ngang
    backgroundColor: "#f5f5f5",
    padding: 20,
  },
  greeting: {
    fontSize: 22,
    fontWeight: "600",
    marginBottom: 24,
    color: "#333",
    textAlign: "center",
  },
  button: {
    backgroundColor: "#1e88e5",
    borderRadius: 8,
    paddingHorizontal: 20,
    paddingVertical: 8,
  },
  buttonText: {
    fontSize: 16,
    color: "white",
  },
});

export default Profile;
