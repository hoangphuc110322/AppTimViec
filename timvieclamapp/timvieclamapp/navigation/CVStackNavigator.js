import { createNativeStackNavigator } from "@react-navigation/native-stack";
import CVManager from "../components/CVManager";
import UploadCV from "../components/UploadCV";

const Stack = createNativeStackNavigator();

const CVStackNavigator = () => {
  return (
    <Stack.Navigator>
      <Stack.Screen
        name="cvmanager"
        component={CVManager}
        options={{ headerShown: false }}
      />
      <Stack.Screen
        name="upcv"
        component={UploadCV}
        options={{
          title: "Tải CV lên",
          headerTitleAlign: "center",
        }}
      />
    </Stack.Navigator>
  );
};

export default CVStackNavigator;
