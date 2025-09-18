import { createBottomTabNavigator } from "@react-navigation/bottom-tabs";
import Profile from "../components/User/Profile";
import HomeStackNavigator from "./HomeStackNavigator";
import Ionicons from 'react-native-vector-icons/Ionicons';
import CVStackNavigator from "./CVStackNavigator";

const Tab = createBottomTabNavigator();

const TabNavigator = () => {
  return (
    <Tab.Navigator
      screenOptions={{
        headerShown: false,
        tabBarActiveTintColor: '#4faf5c',
        tabBarInactiveTintColor: '#b2b3b4',
      }}
    >
      <Tab.Screen
        name="home"
        component={HomeStackNavigator}
        options={{
          title: "Home",
          tabBarIcon: ({ color, size }) => (
            <Ionicons name="home" size={size} color={color} />
          ),
        }}
      />
      <Tab.Screen
        name="cv"
        component={CVStackNavigator}
        options={{
          title: "Quản lý CV",
          tabBarIcon: ({ color, size }) => (
            <Ionicons name="document" size={size} color={color} />
          ),
        }}
      />
      <Tab.Screen
        name="profile"
        component={Profile}
        options={{
          title: "Tài khoản",
          tabBarIcon: ({ color, size }) => (
            <Ionicons name="person" size={size} color={color} />
          ),
        }}
      />
    </Tab.Navigator>
  );
};

export default TabNavigator;
