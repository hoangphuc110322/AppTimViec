import { ActivityIndicator, FlatList, View } from "react-native";
import { useContext, useEffect, useState } from "react";
import { Button, Searchbar, TextInput } from "react-native-paper";
import Apis, { authApis, endpoints } from "../../configs/Apis";
import { useNavigation } from "@react-navigation/native";
import MyStyles from "../../styles/MyStyles";
import JobCard from "../card/JobCard";
import { MyUserContext } from "../../configs/MyContexts";
import { getToken } from "../../utils/Utils";
import { SafeAreaView } from "react-native-safe-area-context";
import Ionicons from "react-native-vector-icons/Ionicons";

const Home = () => {
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(false);
  const [page, setPage] = useState(1);
  const [kw, setKw] = useState("");
  const [salary, setSalary] = useState("");
  const navigation = useNavigation();
  const user = useContext(MyUserContext);

  const loadJobs = async () => {
    if (page > 0) {
      try {
        setLoading(true);
        let url = `${endpoints["tin-tuyen-dung"]}?page=${page}`;

        if (kw) url += `&kw=${kw}`;

        if (salary) url += `&muc_luong=${salary}`;

        let res = null;

        if (user) {
          res = await authApis(getToken).get(url);
        } else res = await Apis.get(url);
        setJobs((prev) =>
          page === 1 ? res.data.results : [...prev, ...res.data.results]
        );

        if (res.data.next === null) setPage(0);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    }
  };

  useEffect(() => {
    const delaySearch = setTimeout(() => {
      setPage(1);
      loadJobs();
    }, 500);

    return () => clearTimeout(delaySearch);
  }, [kw, salary]);

  useEffect(() => {
    loadJobs();
  }, [page]);

  const loadMore = () => {
    if (!loading && page > 0) setPage(page + 1);
  };

  return (
    <SafeAreaView style={[MyStyles.container, MyStyles.p]}>
      <View>
        <Searchbar
          placeholder="Tìm việc làm..."
          onChangeText={(text) => setKw(text)}
          value={kw}
          style={{ marginBottom: 8 }}
        />

        <TextInput
          placeholder="Nhập mức lương mong muốn..."
          value={salary}
          onChangeText={(text) => {
            const numericText = text.replace(/[^0-9]/g, "");
            setSalary(numericText);
          }}
          keyboardType="numeric"
          mode="outlined"
          right={<TextInput.Icon icon="cash" />}
          style={{ backgroundColor: "#fff" }}
        />
      </View>

      <Button
        icon="office-building"
        mode="outlined"
        onPress={() => navigation.navigate("Company")}
        style={{
          marginBlock: 10,
          borderRadius: 16,
          backgroundColor: "#00b14f",
          borderWidth: 0,
        }}
        labelStyle={{
          color: "white",
          fontWeight: "bold",
          fontSize: 16,
        }}
      >
        Xem danh sách công ty
      </Button>

      <FlatList
        data={jobs}
        onEndReached={loadMore}
        onEndReachedThreshold={0.5}
        ListFooterComponent={loading && <ActivityIndicator />}
        keyExtractor={(item) => item.id.toString()}
        renderItem={({ item }) => (
          <JobCard
            job={item}
            onPress={() =>
              navigation.navigate("JobDetails", { jobId: item.id })
            }
          />
        )}
      />
    </SafeAreaView>
  );
};

export default Home;
