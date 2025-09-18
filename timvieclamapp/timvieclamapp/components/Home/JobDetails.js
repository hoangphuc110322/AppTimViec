import { useContext, useEffect, useState } from "react";
import { ScrollView, View, StyleSheet, Image } from "react-native";
import {
  Text,
  Chip,
  Button,
  SegmentedButtons,
  ActivityIndicator,
} from "react-native-paper";
import { formatDateDMY, formatSalary, getToken } from "../../utils/Utils";
import { MyUserContext } from "../../configs/MyContexts";
import Apis, { authApis, endpoints } from "../../configs/Apis";
import RenderHtml from "react-native-render-html";
import { useWindowDimensions } from "react-native";
import JobCard from "../card/JobCard";
import { useNavigation } from "@react-navigation/native";

const JobDetail = ({ route }) => {
  const jobId = route.params?.jobId;
  const [jobDetails, setJobDetails] = useState({});
  const [relatedJobs, setRelatedJobs] = useState([]);
  const [tab, setTab] = useState("job");
  const [company, setCompany] = useState({});
  const [CVStatus, setCVStatus] = useState(null);

  const user = useContext(MyUserContext);
  const navigation = useNavigation();
  const { width } = useWindowDimensions();

  const loadJobDetails = async () => {
    let res = null;
    if (user) {
      const token = await getToken();
      res = await authApis(token).get(
        endpoints["tin-tuyen-dung-chi-tiet"](jobId)
      );
    } else {
      res = await Apis.get(endpoints["tin-tuyen-dung-chi-tiet"](jobId));
    }
    setJobDetails(res.data);
  };

  const loadCompany = async () => {
    let res = await Apis.get(
      endpoints["cong-ty-chi-tiet"](jobDetails.cong_ty?.id)
    );
    setCompany(res.data);
  };

  const loadRelatedJobs = async () => {
    let res = await Apis.get(
      endpoints["cong-ty-tin-tuyen-dung"](jobDetails.cong_ty?.id)
    );
    const filteredJobs = res.data.filter((job) => job.id !== jobId);
    setRelatedJobs(filteredJobs);
  };

  const submitCV = () => {
    if (!user) {
      navigation.navigate("login");
      return;
    }
    navigation.navigate("SubmitCV", {
      jobId: jobId,
    });
  };

  useEffect(() => {
    loadJobDetails();
  }, [jobId]);

  useEffect(() => {
    if (jobDetails.cong_ty?.id) {
      loadCompany();
      loadRelatedJobs();
    }
  }, [jobDetails]);

  useEffect(() => {
    setTab("job");
  }, [jobId]);

  if (!jobDetails || Object.keys(jobDetails).length === 0) {
    return <ActivityIndicator style={{ marginTop: 32 }} />;
  }

  const renderJobTab = () => (
    <View style={styles.card}>
      <View style={styles.infoChips}>
        <Chip icon="map-marker" style={styles.chip}>
          {jobDetails.dia_diem}
        </Chip>
        <Chip icon="calendar" style={styles.chip}>
          Hạn: {formatDateDMY(jobDetails.ngay_ket_thuc)}
        </Chip>
        <Chip icon="cash" style={styles.chip}>
          {jobDetails.luong_toi_thieu || jobDetails.luong_toi_da
            ? `${formatSalary(jobDetails.luong_toi_thieu)} - ${formatSalary(
                jobDetails.luong_toi_da
              )}`
            : "Thương lượng"}
        </Chip>
        <Chip icon="briefcase" style={styles.chip}>
          {jobDetails.kinh_nghiem != null
            ? `${jobDetails.kinh_nghiem} năm KN`
            : "Không yêu cầu"}
        </Chip>
      </View>

      {jobDetails.ky_nang?.length > 0 && (
        <>
          <Text style={styles.sectionTitle}>🎯 Kỹ năng yêu cầu</Text>
          <View style={styles.skillChips}>
            {jobDetails.ky_nang.map((k) => (
              <Chip key={k.id} style={styles.skillChip} mode="outlined">
                {k.ten}
              </Chip>
            ))}
          </View>
        </>
      )}

      <Text style={styles.sectionTitle}>📝 Mô tả công việc</Text>
      <RenderHtml
        contentWidth={width}
        source={{ html: jobDetails.mo_ta_cong_viec || "<p>Không có mô tả</p>" }}
      />

      <Text style={styles.sectionTitle}>📌 Yêu cầu ứng viên</Text>
      <RenderHtml
        contentWidth={width}
        source={{
          html: jobDetails.yeu_cau_ky_nang || "<p>Không có yêu cầu</p>",
        }}
      />
    </View>
  );

  const renderCompanyTab = () => (
    <View style={styles.card}>
      <Text style={styles.companyTitle}>{company?.ten_cong_ty}</Text>

      {company?.dia_chi && (
        <>
          <Text style={styles.sectionTitle}>📍 Địa chỉ</Text>
          <RenderHtml contentWidth={width} source={{ html: company.dia_chi }} />
        </>
      )}

      {company?.gioi_thieu && (
        <>
          <Text style={styles.sectionTitle}>🏢 Giới thiệu công ty</Text>
          <RenderHtml
            contentWidth={width}
            source={{ html: company.gioi_thieu }}
          />
        </>
      )}

      {relatedJobs?.length > 0 && (
        <>
          <Text style={styles.sectionTitle}>💼 Việc làm khác từ công ty</Text>
          {relatedJobs.map((job) => (
            <JobCard key={job.id} job={job} />
          ))}
        </>
      )}
    </View>
  );

  return (
    <View style={{ flex: 1, backgroundColor: "#f5f5f5" }}>
      <ScrollView style={styles.container}>
        {/* Header */}
        <View style={styles.header}>
          {jobDetails.cong_ty?.anh_logo && (
            <Image
              source={{ uri: jobDetails.cong_ty?.anh_logo }}
              style={styles.jobImage}
              resizeMode="cover"
            />
          )}
          <View style={styles.headerText}>
            <Text variant="titleLarge" style={styles.jobTitle}>
              {jobDetails.ten_tuyen_dung}
            </Text>
            <Text variant="bodyMedium" style={styles.companyName}>
              {company?.ten_cong_ty}
            </Text>
          </View>
        </View>

        <SegmentedButtons
          value={tab}
          onValueChange={setTab}
          buttons={[
            { value: "job", label: "Thông tin tuyển dụng" },
            { value: "company", label: "Thông tin công ty" },
          ]}
          style={{ marginBottom: 16 }}
        />

        {tab === "job" ? renderJobTab() : renderCompanyTab()}
      </ScrollView>

      <View style={styles.actions}>
        <Button
          mode="contained"
          onPress={() => submitCV()}
          style={styles.applyBtn}
          icon="send"
          disabled={jobDetails.da_ung_tuyen !== "NULL"}
        >
          {jobDetails.da_ung_tuyen === "NULL" ? "ỨNG TUYỂN" : jobDetails.da_ung_tuyen === "CHO_XET_DUYET" ? "ĐANG CHỜ XÉT DUYỆT" : jobDetails.da_ung_tuyen === "PHU_HOP" ? "ĐÃ ĐƯỢC XÉT DUYỆT" : " CV CỦA BẠN BỊ TỪ CHỐI"}
        </Button>
      </View>
    </View>
  );
};

// ✅ Style hiện đại hóa
const styles = StyleSheet.create({
  container: {
    padding: 16,
    flex: 1,
    marginBottom: 75,
  },
  header: {
    flexDirection: "row",
    marginBottom: 16,
    backgroundColor: "#fff",
    padding: 12,
    borderRadius: 12,
    elevation: 3,
  },
  jobImage: {
    width: 80,
    height: 80,
    borderRadius: 12,
    marginRight: 12,
  },
  headerText: {
    flex: 1,
    justifyContent: "center",
  },
  jobTitle: {
    fontWeight: "bold",
    fontSize: 18,
  },
  companyName: {
    color: "#777",
    marginTop: 6,
  },
  card: {
    backgroundColor: "#fff",
    borderRadius: 12,
    padding: 16,
    elevation: 3,
    marginBottom: 50,
  },
  infoChips: {
    flexDirection: "row",
    flexWrap: "wrap",
    marginBottom: 12,
  },
  chip: {
    marginRight: 8,
    marginBottom: 8,
    backgroundColor: "#e0f7fa",
  },
  sectionTitle: {
    fontSize: 16,
    fontWeight: "bold",
    marginTop: 16,
    marginBottom: 8,
  },
  skillChips: {
    flexDirection: "row",
    flexWrap: "wrap",
    marginTop: 4,
  },
  skillChip: {
    marginRight: 8,
    marginBottom: 8,
  },
  companyTitle: {
    fontSize: 20,
    fontWeight: "bold",
    marginBottom: 12,
  },
  actions: {
    position: "absolute",
    bottom: 0,
    left: 0,
    right: 0,
    padding: 16,
    backgroundColor: "#ffffff",
    borderTopColor: "#ddd",
    borderTopWidth: 1,
    shadowColor: "#000",
    shadowOffset: { width: 0, height: -2 },
    shadowOpacity: 0.05,
    shadowRadius: 6,
    elevation: 10,
  },
  applyBtn: {
    flex: 1,
    paddingVertical: 8,
    borderRadius: 8,
  },
});

export default JobDetail;
