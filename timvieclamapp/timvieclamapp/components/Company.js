import { FlatList, Text, View } from "react-native";
import { ActivityIndicator, Searchbar } from "react-native-paper";
import CompanyCard from "./card/CompanyCard";
import { useContext, useEffect, useState } from "react";
import Apis, { authApis, endpoints } from "../configs/Apis";
import { getToken } from "../utils/Utils";
import MyStyles from "../styles/MyStyles";
import { MyUserContext } from "../configs/MyContexts";

const Company = () => {
  const [companies, setCompanies] = useState({});
  const [page, setPage] = useState(1);
  const [q, setQ] = useState("");
  const [loading, setLoading] = useState(false);
  const user = useContext(MyUserContext);

  const loadCompanies = async () => {
    if (page > 0) {
      try {
        setLoading(true);
        const token = await getToken();
        const url = `${endpoints["cong-ty"]}?page=${page}`;

        if (q) url += `&q=${q}`;

        let res = null;

        if (user) {
          res = await authApis(token).get(url);
        } else res = await Apis.get(url);

        setCompanies((prev) =>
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
      loadCompanies();
    }, 500);

    return () => clearTimeout(delaySearch);
  }, [q]);

  useEffect(() => {
    loadCompanies();
  }, [page]);

  const loadMore = () => {
    if (!loading && page > 0) setPage((prev) => prev + 1);
  };

  return (
    <View style={[MyStyles.container, MyStyles.p]}>
      <Searchbar
        placeholder="Tìm việc làm..."
        onChangeText={(text) => setQ(text)}
        value={q}
        style={{
          marginBottom: 30,
          marginTop: 15,
          backgroundColor: "#fff",
          borderWidth: 1,
          borderColor: "#ddd",
          borderRadius: 10,
        }}
      />

      <FlatList
        data={companies}
        onEndReached={loadMore}
        onEndReachedThreshold={0.5}
        keyExtractor={(item) => item.id.toString()}
        renderItem={({ item }) => <CompanyCard company={item} />}
        ListFooterComponent={loading && <ActivityIndicator />}
      />
    </View>
  );
};

export default Company;
