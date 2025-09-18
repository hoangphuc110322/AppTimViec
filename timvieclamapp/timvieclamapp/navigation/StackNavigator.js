import { createNativeStackNavigator } from "@react-navigation/native-stack";
import Login from "../components/User/Login";
import Register from "../components/User/Register";
import TabNavigator from "./TabNavigator";

const Stack = createNativeStackNavigator();

const StackNavigator = () => {
  return (
    <Stack.Navigator>
      <Stack.Screen
        name="trang-chu"
        component={TabNavigator}
        options={{ title: "", headerShown: false }}
      />
      <Stack.Screen
        name="login"
        component={Login}
        options={{ title: "Đăng nhập", headerShown: false }}
      />
      <Stack.Screen
        name="register"
        component={Register}
        options={{ title: "Đăng ký", headerShown: false  }}
      />
    </Stack.Navigator>
  );
};

export default StackNavigator;
