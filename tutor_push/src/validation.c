/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   validation.c                                       :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/07 12:00:07 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/07 12:06:46 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

int	ft_parse_int(const char *s, int *out);
int	ft_is_number(const char *s);
int	ft_is_negative(const char *s);

int	ft_is_number(const char *s)
{
	int	has_digit;

	if (!s || !*s)
		return (0);
	if (*s == '+' || *s == '-')
		s++;
	has_digit = 0;
	while (*s)
	{
		if (*s < '0' || *s > '9')
			return (0);
		has_digit = 1;
		s++;
	}
	return (has_digit);
}

int	ft_is_negative(const char *s)
{
	int	i;

	if (!ft_is_number(s) || s[0] != '-')
		return (0);
	i = 1;
	while (s[i])
	{
		if (s[i] >= '1' && s[i] <= '9')
			return (1);
		i++;
	}
	return (0);
}

static int	parse_digits_checked(const char *s, int neg, int *out)
{
	unsigned long	acc;
	unsigned long	max_mag;
	unsigned int	digit;

	max_mag = 2147483647UL + (unsigned long)neg;
	acc = 0;
	while (*s)
	{
		if (*s < '0' || *s > '9')
			return (0);
		digit = (unsigned int)(*s - '0');
		if (acc > (max_mag - digit) / 10UL)
			return (0);
		acc = acc * 10UL + digit;
		s++;
	}
	if (neg && acc == 2147483648UL)
		*out = -2147483648;
	else if (neg)
		*out = -(int)acc;
	else
		*out = (int)acc;
	return (1);
}

int	ft_parse_int(const char *s, int *out)
{
	int	neg;

	if (!s || !out || !*s)
		return (0);
	neg = 0;
	if (*s == '+' || *s == '-')
	{
		if (*s == '-')
			neg = 1;
		s++;
	}
	if (!*s)
		return (0);
	return (parse_digits_checked(s, neg, out));
}
int	ft_has_duplicates(int *arr, int size)
{
	int	i;
	int	j;

	if (!arr || size <= 1)
		return (0);
	i = 0;
	while (i < size - 1)
	{
		j = i + 1;
		while (j < size)
		{
			if (arr[i] == arr[j])
				return (1);
			j++;
		}
		i++;
	}
	return (0);
}
