import React from "react";
import { View, Image, StyleSheet, TouchableOpacity } from "react-native";
import { Chip, Text, Card } from "react-native-paper";
import { formatDateDMY, formatSalary } from "../../utils/Utils";
import { useNavigation } from "@react-navigation/native";

const JobCard = ({ job }) => {
  const navigation = useNavigation();

  const handlePress = () => {
    navigation.navigate("JobDetails", { jobId: job.id });
  };

  return (
    <TouchableOpacity onPress={handlePress} activeOpacity={0.85}>
      <Card style={styles.card} elevation={2}>
        <Card.Content>
          <View style={styles.header}>
            <Image source={{ uri: job.cong_ty.anh_logo }} style={styles.logo} />
            <View style={styles.headerText}>
              <Text
                variant="titleMedium"
                style={styles.jobTitle}
                numberOfLines={2}
              >
                {job.ten_tuyen_dung}
              </Text>
              <Text variant="bodySmall" style={styles.companyName}>
                {job.cong_ty.ten_cong_ty}
              </Text>
            </View>
          </View>

          <View style={styles.infoRow}>
            <Chip icon="map-marker" style={styles.chip} compact>
              {job.dia_diem}
            </Chip>
            <Chip icon="calendar" style={styles.chip} compact>
              {formatDateDMY(job.ngay_ket_thuc)}
            </Chip>
            <Chip icon="cash" style={styles.chip} compact>
              {job.luong_toi_thieu || job.luong_toi_da
                ? `${formatSalary(job.luong_toi_thieu)} - ${formatSalary(
                    job.luong_toi_da
                  )}`
                : "Thương lượng"}
            </Chip>
          </View>
        </Card.Content>
      </Card>
    </TouchableOpacity>
  );
};

const styles = StyleSheet.create({
  card: {
    marginHorizontal: 16,
    marginVertical: 8,
    borderRadius: 16,
  },
  header: {
    flexDirection: "row",
    marginBottom: 10,
  },
  logo: {
    width: 60,
    height: 60,
    borderRadius: 12,
    marginRight: 12,
  },
  headerText: {
    flex: 1,
    justifyContent: "center",
  },
  jobTitle: {
    fontWeight: "700",
    fontSize: 16,
  },
  companyName: {
    color: "#777",
    marginTop: 4,
  },
  infoRow: {
    flexDirection: "row",
    flexWrap: "wrap",
    marginTop: 6,
    gap: 8,
  },
  chip: {
    backgroundColor: "#f6f6f6",
  },
  statusRow: {
    flexDirection: "row",
    marginTop: 10,
    gap: 8,
  },
  statusChip: {
    height: 28,
  },
  appliedText: {
    color: "#157347",
    fontWeight: "600",
  },
  savedText: {
    color: "#0b7285",
    fontWeight: "600",
  },
});

export default JobCard;
