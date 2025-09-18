import AsyncStorage from "@react-native-async-storage/async-storage";

export const getToken = async () => {
  return await AsyncStorage.getItem("token");
};

export const formatSalary = (amount) => {
  if (!amount) return null; // Trả null nếu không có lương
  if (amount >= 1_000_000) {
    return (amount / 1_000_000).toFixed(amount % 1_000_000 === 0 ? 0 : 1) + "tr";
  }
  return (amount / 100_000).toFixed(0) + " trăm";
};

export function formatDateDMY(dateString) {
  const date = new Date(dateString);
  return `${date.getDate()}-${date.getMonth() + 1}-${date.getFullYear()}`;
}


