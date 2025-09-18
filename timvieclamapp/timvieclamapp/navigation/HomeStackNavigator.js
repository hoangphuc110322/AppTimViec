import { createNativeStackNavigator } from "@react-navigation/native-stack";
import Home from "../components/Home/Home";
import JobDetail from "../components/Home/JobDetails";
import SubmitCV from "../components/Home/SubmitCV";
import Company from "../components/Company";
import CompanyDetail from "../components/CompanyDetail";

const Stack = createNativeStackNavigator();

const HomeStackNavigator = () => {
  return (
    <Stack.Navigator>
      <Stack.Screen
        name="Home"
        component={Home}
        options={{ headerShown: false }}
      />
      <Stack.Screen
        name="JobDetails"
        component={JobDetail}
        options={{ title: "Chi tiết tin tuyển dụng" }}
      />
      <Stack.Screen
        name="SubmitCV"
        component={SubmitCV}
        options={{ title: "Ứng tuyển" }}
      />
      <Stack.Screen
        name="Company"
        component={Company}
        options={{ title: "Danh sách các công ty" }}
      />
      <Stack.Screen
        name="CompanyDetail"
        component={CompanyDetail}
        options={{ headerShown: false }}
      />
    </Stack.Navigator>
  );
};

export default HomeStackNavigator;
